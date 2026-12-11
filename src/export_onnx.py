"""Export the trained grader to ONNX with a class-activation-map second output.

Output 0: logits        [B,5]     -> softmax gives the grade distribution
Output 1: cam           [B,5,7,7] -> per-location class scores, for the heat map
"""
import os, sys, json, numpy as np, torch, timm, torch.nn.functional as F

sys.path.insert(0, os.path.dirname(__file__))
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "models")


class GraderWithCAM(torch.nn.Module):
    """MobileNetV3 plus a spatial class-score map taken from the same head.

    conv_head is 1x1, so applying head-without-pooling at every spatial location
    gives a class activation map that is exactly consistent with the logits
    except for the non-linearity's position (standard CAM approximation).
    """

    def __init__(self, m):
        super().__init__()
        self.m = m

    def forward(self, x):
        feats = self.m.forward_features(x)                 # [B,960,7,7]
        logits = self.m.forward_head(feats)                # [B,5]
        h = self.m.act2(self.m.conv_head(feats))           # [B,1280,7,7]
        w = self.m.classifier.weight                       # [5,1280]
        cam = torch.einsum("bchw,kc->bkhw", h, w)          # [B,5,7,7]
        return logits, cam


def _inline_weights(path: str) -> None:
    """Fold any external .onnx.data back in: the browser must fetch ONE file."""
    import onnx
    m = onnx.load(path)                      # pulls in external data
    onnx.save_model(m, path, save_as_external_data=False)
    side = path + ".data"
    if os.path.exists(side):
        os.remove(side)


def main():
    ck = torch.load(f"{OUT}/best.pt", map_location="cpu", weights_only=False)
    m = timm.create_model("mobilenetv3_large_100", pretrained=False, num_classes=5)
    m.load_state_dict(ck["state_dict"])
    m.eval()
    wrapped = GraderWithCAM(m).eval()

    x = torch.randn(1, 3, 224, 224)
    with torch.no_grad():
        lg, cam = wrapped(x)
        ref = m(x)
    assert torch.allclose(lg, ref, atol=1e-5), "wrapper changed the logits"
    print("logits", tuple(lg.shape), "cam", tuple(cam.shape))

    path = f"{OUT}/nigahban.onnx"
    torch.onnx.export(
        wrapped, x, path,
        input_names=["image"], output_names=["logits", "cam"],
        dynamic_axes={"image": {0: "batch"}, "logits": {0: "batch"}, "cam": {0: "batch"}},
        opset_version=17, do_constant_folding=True,
    )
    _inline_weights(path)
    print("fp32", round(os.path.getsize(path) / 1e6, 2), "MB")

    # Dynamic int8 for the shipped file, kept only if accuracy survives (checked in evaluate.py)
    try:
        from onnxruntime.quantization import quantize_dynamic, QuantType
        qpath = f"{OUT}/nigahban.int8.onnx"
        quantize_dynamic(path, qpath, weight_type=QuantType.QUInt8)
        print("int8", round(os.path.getsize(qpath) / 1e6, 2), "MB")
    except Exception as e:
        print("quantisation skipped:", e)

    json.dump({"thresholds": ck["thresholds"], "val_qwk": ck["val_qwk"],
               "epoch": ck["epoch"], "input": 224,
               "mean": [0.485, 0.456, 0.406], "std": [0.229, 0.224, 0.225]},
              open(f"{OUT}/model_meta.json", "w"), indent=2)
    print("thresholds", ck["thresholds"], "val_qwk", round(ck["val_qwk"], 4))


if __name__ == "__main__":
    main()
