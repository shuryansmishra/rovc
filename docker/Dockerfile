# ==============================================================================
# ROS 2 & Underwater Robotics Environment for Apple Silicon M1 (ARM64)
# Ubuntu 22.04 LTS + ROS 2 Humble Desktop + Gazebo + ArduSub SITL + noVNC Web GUI
# ==============================================================================

FROM osrf/ros:humble-desktop-full

ENV DEBIAN_FRONTEND=noninteractive
ENV SHELL=/bin/bash

# Install system dependencies, desktop GUI, noVNC for browser-based 3D visualization
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    curl \
    wget \
    python3-pip \
    python3-colcon-common-extensions \
    python3-rosdep \
    ros-humble-gazebo-ros-pkgs \
    ros-humble-rviz2 \
    ros-humble-teleop-twist-keyboard \
    ros-humble-geographic-msgs \
    x11vnc \
    xvfb \
    fluxbox \
    novnc \
    websockify \
    net-tools \
    && rm -rf /var/lib/apt/lists/*

# Install underwater and robotics Python packages
RUN pip3 install --no-cache-dir \
    pymavlink \
    pyserial \
    opencv-python-headless \
    filterpy \
    simple-pid

# Setup ROS 2 workspace
WORKDIR /root/ros2_ws/src
RUN /bin/bash -c "source /opt/ros/humble/setup.bash && rosdep update"

# Startup script to launch Xvfb, Fluxbox, and noVNC web server on port 6080
WORKDIR /root
RUN echo '#!/bin/bash\n\
export DISPLAY=:1\n\
Xvfb :1 -screen 0 1600x900x24 &\n\
sleep 1\n\
fluxbox &\n\
x11vnc -display :1 -nopw -listen 0.0.0.0 -forever &\n\
/usr/share/novnc/utils/launch.sh --vnc localhost:5900 --listen 6080 &\n\
source /opt/ros/humble/setup.bash\n\
bash' > /root/entrypoint.sh && chmod +x /root/entrypoint.sh

EXPOSE 6080 14550 14551
ENTRYPOINT ["/root/entrypoint.sh"]

