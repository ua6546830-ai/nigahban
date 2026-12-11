"""Export the ocular-disease screen to a single-file ONNX with a CAM output."""
import os, sys, json, torch, timm
sys.path.insert(0, os.path.dirname(__file__))
from export_onnx import GraderWithCAM, _inline_weights

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "models")

ck = torch.load(f"{OUT}/odir_best.pt", map_location="cpu", weights_only=False)
m = timm.create_model("mobilenetv3_large_100", pretrained=False, num_classes=8)
m.load_state_dict(ck["state_dict"]); m.eval()
w = GraderWithCAM(m).eval()
x = torch.randn(1, 3, 224, 224)
with torch.no_grad():
    assert torch.allclose(w(x)[0], m(x), atol=1e-5)
path = f"{OUT}/nigahban-ocular.onnx"
torch.onnx.export(w, x, path, input_names=["image"], output_names=["logits", "cam"],
                  dynamic_axes={"image": {0: "batch"}}, opset_version=17, do_constant_folding=True)
_inline_weights(path)
json.dump({"classes": ck["classes"], "val_macro_auc": ck["val_macro_auc"],
           "size_mb": round(os.path.getsize(path) / 1e6, 2)},
          open(f"{OUT}/ocular_meta.json", "w"), indent=2)
print("ocular onnx", round(os.path.getsize(path) / 1e6, 2), "MB")
