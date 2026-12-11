"""Dataset over the preprocessed uint8 memmap cache."""
import numpy as np, torch
from torch.utils.data import Dataset
from torchvision.transforms import v2

CACHE = "/tmp/claude-0/s/453496263570/scratchpad/data/cache"
MEAN = (0.485, 0.456, 0.406)
STD = (0.229, 0.224, 0.225)
INPUT = 224

train_tf = v2.Compose([
    v2.RandomHorizontalFlip(), v2.RandomVerticalFlip(),
    v2.RandomRotation(180),                       # fundus images have no canonical rotation
    v2.RandomResizedCrop(INPUT, scale=(0.85, 1.0), ratio=(0.95, 1.05), antialias=True),
    v2.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.15),
    v2.ToDtype(torch.float32, scale=True),
    v2.Normalize(MEAN, STD),
])
eval_tf = v2.Compose([
    v2.Resize(INPUT, antialias=True),
    v2.ToDtype(torch.float32, scale=True),
    v2.Normalize(MEAN, STD),
])


class RetinaDS(Dataset):
    def __init__(self, split: str, train: bool = False):
        self.x = np.load(f"{CACHE}/{split}_x.npy", mmap_mode="r")
        self.y = np.load(f"{CACHE}/{split}_y.npy")
        self.tf = train_tf if train else eval_tf

    def __len__(self):
        return len(self.y)

    def __getitem__(self, i):
        img = torch.from_numpy(np.ascontiguousarray(self.x[i])).permute(2, 0, 1)
        return self.tf(img), int(self.y[i])
