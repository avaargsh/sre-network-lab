"""Two real CPU/Gloo ranks, unequal local sample count, no external services."""
import os
from datetime import timedelta
import torch
import torch.distributed as dist
from torch import nn
from torch.nn.parallel import DistributedDataParallel as DDP

def main():
    torch.set_num_threads(1)
    dist.init_process_group("gloo", timeout=timedelta(seconds=45))
    try:
        rank, world = dist.get_rank(), dist.get_world_size()
        assert world == 2
        x = torch.tensor([[1.], [2.], [3.], [4.]], dtype=torch.float64)
        y = torch.tensor([[3.], [0.], [1.], [2.]], dtype=torch.float64)
        local = slice(0, 1) if rank == 0 else slice(1, 4)
        model = nn.Linear(1, 1, bias=False, dtype=torch.float64)
        with torch.no_grad():
            model.weight.fill_(1.)
        ddp = DDP(model)
        reference = nn.Linear(1, 1, bias=False, dtype=torch.float64)
        with torch.no_grad():
            reference.weight.fill_(1.)
        (reference(x)-y).square().mean().backward()
        expected = reference.weight.grad.detach().clone()
        # Deliberately wrong for unequal sizes: standard DDP averages ranks.
        (ddp(x[local])-y[local]).square().mean().backward()
        wrong = model.weight.grad.detach().clone()
        assert not torch.allclose(wrong, expected)
        ddp.zero_grad(set_to_none=True)
        count = torch.tensor(float(len(x[local])), dtype=torch.float64)
        dist.all_reduce(count)
        assert count.item() == len(x)
        loss = (ddp(x[local])-y[local]).square().sum() * world / count
        loss.backward()
        torch.testing.assert_close(model.weight.grad, expected, atol=1e-12, rtol=1e-12)
        opt = torch.optim.SGD(ddp.parameters(), lr=.01)
        opt.step()
        torch.testing.assert_close(model.weight, 1.-.01*expected, atol=1e-12, rtol=1e-12)
        print(f"rank={rank} wrong={wrong.item()} expected={expected.item()} weight={model.weight.item()} AI-INFRA-DDP PASS", flush=True)
    finally:
        dist.destroy_process_group()

if __name__ == "__main__":
    main()
