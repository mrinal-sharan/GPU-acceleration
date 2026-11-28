import torch

results = []  # (tensor size, .item() in loop?, ms per op)

sample = torch.randn(1, 1, device="mps")
start = torch.mps.Event(enable_timing=True)
end = torch.mps.Event(enable_timing=True)


# Warm-up (also zeroes `sample`, so it never overflows)
for i in range(10):
    sample -= sample

# ---------- [1,1] tensor ----------
start.record()
for i in range(1000):
    sample += sample
    num = sample.item()

end.record()
torch.mps.synchronize()
ms = start.elapsed_time(end)
results.append(("[1,1]", "yes", ms / 1000))


start.record()
for i in range(1000):
    sample += sample

end.record()
torch.mps.synchronize()
ms1 = start.elapsed_time(end)
results.append(("[1,1]", "no", ms1 / 1000))

# ---------- [50,50] tensor ----------
sample2 = torch.randn(50, 50, device="mps")

start.record()
for i in range(1000):
    sample2 += sample2
    num = sample2[1][1].item()

end.record()
torch.mps.synchronize()
ms3 = start.elapsed_time(end)
results.append(("[50,50]", "yes", ms3 / 1000))


start.record()
for i in range(1000):
    sample2 += sample2

end.record()
torch.mps.synchronize()
ms3 = start.elapsed_time(end)
results.append(("[50,50]", "no", ms3 / 1000))

# ---------- [2000,20000] tensor ----------
sample3 = torch.randn(2000, 20000, device="mps")

start.record()
for i in range(1000):
    sample3 += sample3
    num = sample3[1][1].item()

end.record()
torch.mps.synchronize()
ms3 = start.elapsed_time(end)
results.append(("[2000,20000]", "yes", ms3 / 1000))


start.record()
for i in range(1000):
    sample3 += sample3  # was sample2 by mistake

end.record()
torch.mps.synchronize()
ms3 = start.elapsed_time(end)
results.append(("[2000,20000]", "no", ms3 / 1000))

# ---------- Results table ----------
print()
print(f"{'Tensor':<14}{'.item() in loop':<17}{'ms per op':>10}")
print("-" * 41)
for size, synced, per_op in results:
    print(f"{size:<14}{synced:<17}{per_op:>10.4f}")