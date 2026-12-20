FROM ros:jazzy-ros-base

SHELL ["/bin/bash", "-c"]
WORKDIR /workspace

ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        python3-colcon-common-extensions python3-rosdep \
        liburdfdom-tools libgl1-mesa-dri xvfb xauth \
    && rosdep update --rosdistro jazzy

# Resolve ROS dependencies from the same manifest used by the native build.
COPY src/mobile_manipulator_demo/package.xml src/mobile_manipulator_demo/package.xml
RUN apt-get update \
    && rosdep install --from-paths src --ignore-src --rosdistro jazzy -y \
    && rm -rf /var/lib/apt/lists/*

COPY src/ src/
COPY build.sh env.sh run_demo.sh check_demo.sh ./
COPY docker/entrypoint.sh /usr/local/bin/stet302-entrypoint
RUN chmod +x ./*.sh /usr/local/bin/stet302-entrypoint \
    && ./build.sh

# The default image works on machines without a dedicated GPU.
ENV LIBGL_ALWAYS_SOFTWARE=1
ENV QT_X11_NO_MITSHM=1
ENV GZ_PARTITION=stet302_docker
ENTRYPOINT ["/usr/local/bin/stet302-entrypoint"]
CMD []
