"""Run See-through using local checkpoints. One image and unique output directory per run."""
import os,sys,argparse,time
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root/'repo')
os.environ['OMP_NUM_THREADS']='6'
from utils.inference_utils import apply_layerdiff,apply_marigold,further_extr
from utils.torch_utils import seed_everything
import torch
parser=argparse.ArgumentParser()
parser.add_argument("stage",choices=["layers","depth","psd","check"])
parser.add_argument("source",type=Path,nargs="?")
parser.add_argument("out",type=Path,nargs="?")
parser.add_argument("size",type=int,nargs="?")
args=parser.parse_args()
print(torch.__version__,torch.cuda.get_device_name(),torch.cuda.mem_get_info())
if args.stage=="check":
    raise SystemExit(0)
if None in (args.source,args.out,args.size):
    parser.error("source, out and size are required for inference")
start=time.time()
seed_everything(42)
source=str(args.source)
dest=str(args.out)
if args.stage=="layers":
    apply_layerdiff(source,str(root/'model'),save_dir=dest,resolution=args.size,group_offload=True,num_inference_steps=30,seed=42)
elif args.stage=="depth":
    apply_marigold(source,str(root/'depth'),save_dir=dest,resolution=min(768,args.size),group_offload=True,seed=42)
elif args.stage=="psd":
    further_extr(str(args.out/args.source.stem),rotate=False,save_to_psd=True,tblr_split=True)
print(args.stage,round(time.time()-start,2),'seconds, peak allocated GiB',round(torch.cuda.max_memory_allocated()/2**30,2))
