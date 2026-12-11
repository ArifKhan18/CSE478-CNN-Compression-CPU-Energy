# Compression Recipe Card - xray

Energy column: `net_energy_per_inf_mj`; energy mode(s): ['codecarbon:RAM:,GPU:,CPU:windows_emi']

## mobilenetv2

| Accuracy budget | Best config | Acc. drop (pp) | Size saving | MACs saving | Latency saving | Energy saving | Break-even N* |
|---|---|---|---|---|---|---|---|
| <= 0.5 pp | S60 | -0.48 | 79.3% | 81.2% | 36.8% | 39.6% | 50,017 |
| <= 1.0 pp | S60 | -0.48 | 79.3% | 81.2% | 36.8% | 39.6% | 50,017 |
| <= 2.0 pp | S60+Q | 1.82 | 90.9% | 81.2% | 69.9% | 72.0% | 33,402 |
| <= 5.0 pp | S60+Q | 1.82 | 90.9% | 81.2% | 69.9% | 72.0% | 33,402 |

## resnet18

| Accuracy budget | Best config | Acc. drop (pp) | Size saving | MACs saving | Latency saving | Energy saving | Break-even N* |
|---|---|---|---|---|---|---|---|
| <= 0.5 pp | S60+Q | -1.34 | 95.7% | 82.7% | 87.9% | 87.8% | 10,078 |
| <= 1.0 pp | S60+Q | -1.34 | 95.7% | 82.7% | 87.9% | 87.8% | 10,078 |
| <= 2.0 pp | S60+Q | -1.34 | 95.7% | 82.7% | 87.9% | 87.8% | 10,078 |
| <= 5.0 pp | S60+Q | -1.34 | 95.7% | 82.7% | 87.9% | 87.8% | 10,078 |
