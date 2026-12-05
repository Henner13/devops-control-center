FROM ubuntu:24.04
RUN apt update && apt install -y python3 openssh-server sudo 
RUN mkdir -p /run/sshd
RUN useradd -m dcc -s /bin/bash
RUN echo "dcc ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/dcc && chmod 0440 /etc/sudoers.d/dcc

RUN mkdir -p /home/dcc/.ssh
COPY dcc_lab.pub /home/dcc/.ssh/authorized_keys
RUN chown -R dcc:dcc /home/dcc/.ssh && \
    chmod 700 /home/dcc/.ssh && \
    chmod 600 /home/dcc/.ssh/authorized_keys

RUN printf 'PasswordAuthentication no\nPermitRootLogin no\n' \
    > /etc/ssh/sshd_config.d/00-lab.conf

CMD ["/usr/sbin/sshd", "-D"]
