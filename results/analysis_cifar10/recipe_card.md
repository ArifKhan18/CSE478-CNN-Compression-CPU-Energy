# Compression Recipe Card - cifar10

Energy column: `net_energy_per_inf_mj`; energy mode(s): ['codecarbon:RAM:,GPU:,CPU:windows_emi']

## mobilenetv2

| Accuracy budget | Best config | Acc. drop (pp) | Size saving | MACs saving | Latency saving | Energy saving | Break-even N* |
|---|---|---|---|---|---|---|---|
| <= 0.5 pp | S20+Q | 0.30 | 78.3% | 34.9% | 58.6% | 59.1% | 349,975 |
| <= 1.0 pp | S20+Q | 0.30 | 78.3% | 34.9% | 58.6% | 59.1% | 349,975 |
| <= 2.0 pp | S60+Q | 1.62 | 90.9% | 81.8% | 63.4% | 64.4% | 175,298 |
| <= 5.0 pp | S60+Q | 1.62 | 90.9% | 81.8% | 63.4% | 64.4% | 175,298 |

## resnet18

| Accuracy budget | Best config | Acc. drop (pp) | Size saving | MACs saving | Latency saving | Energy saving | Break-even N* |
|---|---|---|---|---|---|---|---|
| <= 0.5 pp | S20+Q | 0.06 | 83.7% | 36.3% | 75.1% | 75.1% | 190,844 |
| <= 1.0 pp | S40+Q | 0.54 | 90.7% | 64.3% | 81.0% | 80.9% | 138,411 |
| <= 2.0 pp | S60+Q | 1.19 | 95.7% | 84.2% | 86.8% | 85.9% | 80,031 |
| <= 5.0 pp | S60+Q | 1.19 | 95.7% | 84.2% | 86.8% | 85.9% | 80,031 |
