"""Two local CPU Gloo ranks; no physical GPU or external network."""
from datetime import timedelta
import torch
import torch.distributed as dist

def main():
    torch.set_num_threads(1)
    dist.init_process_group("gloo", timeout=timedelta(seconds=45))
    try:
        rank = dist.get_rank()
        assert dist.get_world_size() == 2
        x = torch.tensor([1,2,3,4],dtype=torch.int64)*(10 if rank else 1)
        gathered=[torch.empty_like(x) for _ in range(2)]
        dist.all_gather(gathered,x)
        assert [t.tolist() for t in gathered]==[[1,2,3,4],[10,20,30,40]]
        reduced=x.clone()
        dist.all_reduce(reduced,op=dist.ReduceOp.SUM)
        assert reduced.tolist()==[11,22,33,44]
        value=torch.tensor([42 if rank==0 else -1])
        dist.broadcast(value,src=0)
        assert value.item()==42
        print(f"rank={rank} all_gather={torch.cat(gathered).tolist()} all_reduce={reduced.tolist()} broadcast={value.item()} AI-INFRA-COLLECTIVES PASS",flush=True)
    finally:
        dist.destroy_process_group()

if __name__=="__main__":
    main()
