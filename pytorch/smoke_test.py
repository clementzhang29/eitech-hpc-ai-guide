import json
import os
import platform
import socket
import sys
from datetime import datetime, timezone
from pathlib import Path

import torch
import numpy as np

device, output = sys.argv[1:]
torch.set_num_threads(2)
torch.manual_seed(20261126)
if device == "cuda":
    assert torch.cuda.is_available(), "CUDA unavailable in allocated GPU job"
    torch.backends.cuda.matmul.allow_tf32 = False
a = torch.randn(128, 128)
b = torch.randn(128, 128)
reference = a @ b
actual = (a.to(device) @ b.to(device)).cpu()
torch.testing.assert_close(actual, reference, rtol=1e-4, atol=1e-4)
array = np.arange(12, dtype=np.float32).reshape(3, 4)
roundtrip = torch.from_numpy(array).to(device).square().cpu().numpy()
np.testing.assert_allclose(roundtrip, array ** 2)
x = torch.randn(256, 4, device=device)
y = x @ torch.tensor([[1.0], [2.0], [-1.0], [0.5]], device=device)
model = torch.nn.Linear(4, 1).to(device)
optimizer = torch.optim.SGD(model.parameters(), lr=0.1)
losses = []
for _ in range(40):
    optimizer.zero_grad()
    loss = torch.nn.functional.mse_loss(model(x), y)
    assert torch.isfinite(loss).item()
    losses.append(loss.item())
    loss.backward()
    assert all(torch.isfinite(p.grad).all().item() for p in model.parameters())
    optimizer.step()
assert losses[-1] < losses[0] * 0.01, losses
if device == "cuda":
    torch.cuda.synchronize()
result = {
    "status": "PASSED", "device": device,
    "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    "job_id": os.environ.get("SLURM_JOB_ID"), "node": socket.gethostname(),
    "python": platform.python_version(), "torch": torch.__version__,
    "numpy": np.__version__,
    "compiled_cuda": torch.version.cuda,
    "gpu": torch.cuda.get_device_name(0) if device == "cuda" else None,
    "visible_gpu_count": torch.cuda.device_count() if device == "cuda" else 0,
    "matmul_max_abs_error": (actual - reference).abs().max().item(),
    "initial_loss": losses[0], "final_loss": losses[-1],
    "checks": ["matrix multiplication", "NumPy roundtrip", "finite gradients", "optimizer convergence"],
}
Path(output).write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps(result, indent=2))
