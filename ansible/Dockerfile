# Ansible control node in a container, so Ansible runs the same on Windows,
# macOS, Linux and GitHub Actions. It talks to the app containers through the
# host's Docker socket (mounted at run time).
FROM docker:cli

# "ansible" (not ansible-core) ships the community.docker and community.general
# collections used by the inventory and playbook.
RUN apk add --no-cache ansible bash

WORKDIR /ansible
ENV ANSIBLE_CONFIG=/ansible/ansible.cfg

CMD ["ansible-playbook", "install_monitoring.yml"]
