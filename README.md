<h1 align="center">LeRobot · HIL-SERL</h1>
<p align="center"><strong>Human-in-the-loop reinforcement learning for robotic manipulation</strong></p>
<p align="center">
  <a href="docs/source/installation.mdx"><img alt="Python 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-336994?logo=python&logoColor=white"></a>
  <a href="docs/source/so100.mdx"><img alt="SO-100" src="https://img.shields.io/badge/Robot-SO--100-E97424"></a>
  <a href="src/lerobot/rl/learner.py"><img alt="Soft Actor-Critic" src="https://img.shields.io/badge/Policy-SAC-167970"></a>
  <a href="LICENSE"><img alt="Apache 2.0" src="https://img.shields.io/badge/License-Apache%202.0-475569"></a>
</p>
<p align="center">
  <a href="#installation">Installation</a> · <a href="#configuration">Configuration</a> · <a href="#demonstrations">Demonstrations</a> · <a href="#reward-classifier">Reward classifier</a> · <a href="#online-training">Online training</a>
</p>

<p align="center">
  <img src="media/so100/leader_follower.webp" width="510" alt="SO-100 leader and follower arms">
</p>

This repository brings together [LeRobot](https://github.com/huggingface/lerobot) and a HIL-SERL setup for pick-and-lift experiments. The recording configuration uses a top-mounted camera and keyboard control. During online training, a human can take over the arm while a separate learner updates a Soft Actor-Critic policy.

<p align="center">
  <a href="docs/source/hilserl_sim.mdx"><strong>Try the simulator</strong></a> &nbsp;·&nbsp;
  <a href="docs/source/hilserl.mdx"><strong>Follow the real-robot guide</strong></a>
</p>

## Installation

```bash
git clone https://github.com/Sofilyzia/lerobot_hil_serl.git
cd lerobot_hil_serl
conda create -n lerobot_hil_serl python=3.10 -y
conda activate lerobot_hil_serl
python -m pip install -e ".[hilserl,feetech]"
```

Run the commands below from the repository root. The [arm data collection workspace](lerobot_RL_main_arm_data_acquisition/) has its own environment and recording configuration.

## Configuration

| Stage | Configuration | What to check |
|:---|:---|:---|
| Record demonstrations | [env_config.json](env_config.json) | Robot port, camera index, workspace limits and output dataset |
| Collect reward examples | [env_config_capture_reward.json](env_config_capture_reward.json) | Camera crop, task and episode labels |
| Train the classifier | [reward_classifier_train_config.json](reward_classifier_train_config.json) | Reward dataset, image features and training device |
| Train the policy | [rl_train_config.json](rl_train_config.json) | Demonstration dataset, SAC settings and learner address |

**Before connecting the arm**, follow the [hardware setup and calibration guide](docs/source/so100.mdx). The sample files select an SO-100 follower and reference local URDF paths. Check the robot model, joint limits and reset pose against your own setup.

The recording and training examples use different dataset IDs and camera crops. Set the training dataset to your recorded demonstrations and align the image preprocessing. The reward classifier can use a separate labeled dataset.

## Demonstrations

Record the task using the keyboard controls in [gym_manipulator.py](src/lerobot/rl/gym_manipulator.py).

```bash
python -m lerobot.rl.gym_manipulator --config_path env_config.json
```

## Reward classifier

For a visual success signal, collect examples of successful and unsuccessful attempts. Use the same reward dataset ID in the capture and classifier configurations.

```bash
python -m lerobot.rl.gym_manipulator --config_path env_config_capture_reward.json
lerobot-train --config_path reward_classifier_train_config.json
```

Set `env.processor.reward_classifier.pretrained_path` in the training configuration to the trained classifier directory. See the [HIL-SERL guide](docs/source/hilserl.mdx) for labeling and threshold selection.

## Online training

<p align="center">
  <img src="https://huggingface.co/datasets/huggingface/documentation-images/resolve/main/lerobot/hilserl-main-figure.png" width="820" alt="HIL-SERL workflow connecting demonstrations, interventions, the actor and the learner"><br>
  <sub>HIL-SERL workflow by Luo et al. (2024), via the <a href="docs/source/hilserl.mdx">LeRobot guide</a>.</sub>
</p>

Start the [learner](src/lerobot/rl/learner.py) first. The default configuration connects the two processes on the same machine at `127.0.0.1:50051`.

**Terminal 1 · Learner**

```bash
conda activate lerobot_hil_serl
python -m lerobot.rl.learner --config_path rl_train_config.json
```

**Terminal 2 · Actor**

```bash
conda activate lerobot_hil_serl
python -m lerobot.rl.actor --config_path rl_train_config.json
```

The [actor](src/lerobot/rl/actor.py) runs the policy and sends transitions to the learner. The learner updates the policy and sends new weights back to the actor.

## Resources

- [Original launch commands](command.txt) · Proxy and Hugging Face mirror settings
- [Simulation guide](docs/source/hilserl_sim.mdx) · Training without a physical arm
- [LeRobot](https://github.com/huggingface/lerobot) · Upstream library and hardware integrations
- [Apache License 2.0](LICENSE)
