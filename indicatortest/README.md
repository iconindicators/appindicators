indicatortest
---

`indicatortest` exercises a range of indicator functionality.


---
Installation / Updating
-----------------------

<details><summary><b>Debian 12</b></summary>

1. Install operating system packages:

    ```
    sudo apt-get -y install calendar fortune-mod fortunes gir1.2-ayatanaappindicator3-0.1 gnome-shell-extension-appindicator libcairo2-dev libgirepository1.0-dev libnotify-bin pulseaudio-utils python3-pip python3-venv wl-clipboard wmctrl
    ```

1. Create a `Python3` virtual environment at `$HOME/.local/venv_indicators` and install `indicatortest`, including icons, .desktop and run script:
    ```
    indicator=indicatortest && \
    venv=$HOME/.local/venv_indicators && \
    if [ ! -d ${venv} ]; then python3 -m venv ${venv}; fi && \
    . ${venv}/bin/activate && \
    python3 -m pip install --upgrade PyGObject\<=3.50.0 https://github.com/iconindicators/appindicators/releases/download/1.4/indicatortest-1.0.21-py3-none-any.whl && \
    deactivate && \
    . $(ls -d ${venv}/lib/python3.* | head -1)/site-packages/${indicator}/platform/linux/install.sh ${venv}
    ```
1. For the `appindicator` extension to take effect, log out / in (or restart) and in a terminal run:
    ```
    gnome-extensions enable ubuntu-appindicators@ubuntu.com
    ```

1. To locate windows and activate, install the extension [Activate Window By Title](https://extensions.gnome.org/extension/5021/activate-window-by-title).

</details>

<details><summary><b>Debian 13</b></summary>

1. Install operating system packages:

    ```
    sudo apt-get -y install calendar fortune-mod fortunes gir1.2-ayatanaappindicator3-0.1 gnome-shell-extension-appindicator libcairo2-dev libgirepository-2.0-dev libnotify-bin python3-pip python3-venv wl-clipboard wmctrl
    ```

1. Create a `Python3` virtual environment at `$HOME/.local/venv_indicators` and install `indicatortest`, including icons, .desktop and run script:
    ```
    indicator=indicatortest && \
    venv=$HOME/.local/venv_indicators && \
    if [ ! -d ${venv} ]; then python3 -m venv ${venv}; fi && \
    . ${venv}/bin/activate && \
    python3 -m pip install --upgrade PyGObject https://github.com/iconindicators/appindicators/releases/download/1.4/indicatortest-1.0.21-py3-none-any.whl && \
    deactivate && \
    . $(ls -d ${venv}/lib/python3.* | head -1)/site-packages/${indicator}/platform/linux/install.sh ${venv}
    ```
1. For the `appindicator` extension to take effect, log out / in (or restart) and in a terminal run:
    ```
    gnome-extensions enable ubuntu-appindicators@ubuntu.com
    ```

1. To locate windows and activate, install the extension [Activate Window By Title](https://extensions.gnome.org/extension/5021/activate-window-by-title).

</details>

<details><summary><b>Fedora 43 | Fedora 44</b></summary>

1. Install operating system packages:

    ```
    sudo dnf -y install cairo-gobject-devel calendar fortune-mod gcc gobject-introspection-devel libappindicator-gtk3 python3-devel python3-pip wl-clipboard
    ```

1. Create a `Python3` virtual environment at `$HOME/.local/venv_indicators` and install `indicatortest`, including icons, .desktop and run script:
    ```
    indicator=indicatortest && \
    venv=$HOME/.local/venv_indicators && \
    if [ ! -d ${venv} ]; then python3 -m venv ${venv}; fi && \
    . ${venv}/bin/activate && \
    python3 -m pip install --upgrade PyGObject https://github.com/iconindicators/appindicators/releases/download/1.4/indicatortest-1.0.21-py3-none-any.whl && \
    deactivate && \
    . $(ls -d ${venv}/lib/python3.* | head -1)/site-packages/${indicator}/platform/linux/install.sh ${venv}
    ```
1. Install the `GNOME Shell` `AppIndicator and KStatusNotifierItem Support` [extension](https://extensions.gnome.org/extension/615/appindicator-support).

1. To locate windows and activate, install the extension [Activate Window By Title](https://extensions.gnome.org/extension/5021/activate-window-by-title).

</details>

<details><summary><b>Kubuntu 24.04 | Lubuntu 24.04</b></summary>

1. Install operating system packages:

    ```
    sudo apt-get -y install calendar fortune-mod fortunes gir1.2-ayatanaappindicator3-0.1 gir1.2-webkit2-4.1 libcairo2-dev libgirepository1.0-dev libnotify-bin pulseaudio-utils python3-pip python3-venv wl-clipboard wmctrl
    ```

1. Create a `Python3` virtual environment at `$HOME/.local/venv_indicators` and install `indicatortest`, including icons, .desktop and run script:
    ```
    indicator=indicatortest && \
    venv=$HOME/.local/venv_indicators && \
    if [ ! -d ${venv} ]; then python3 -m venv ${venv}; fi && \
    . ${venv}/bin/activate && \
    python3 -m pip install --upgrade PyGObject\<=3.50.0 https://github.com/iconindicators/appindicators/releases/download/1.4/indicatortest-1.0.21-py3-none-any.whl && \
    deactivate && \
    . $(ls -d ${venv}/lib/python3.* | head -1)/site-packages/${indicator}/platform/linux/install.sh ${venv}
    ```
</details>

<details><summary><b>Kubuntu 26.04</b></summary>

1. Install operating system packages:

    ```
    sudo apt-get -y install calendar fortune-mod fortunes gir1.2-ayatanaappindicator3-0.1 gir1.2-webkit2-4.1 libcairo2-dev libgirepository-2.0-dev libnotify-bin python3-pip python3-venv wl-clipboard
    ```

1. Create a `Python3` virtual environment at `$HOME/.local/venv_indicators` and install `indicatortest`, including icons, .desktop and run script:
    ```
    indicator=indicatortest && \
    venv=$HOME/.local/venv_indicators && \
    if [ ! -d ${venv} ]; then python3 -m venv ${venv}; fi && \
    . ${venv}/bin/activate && \
    python3 -m pip install --upgrade PyGObject https://github.com/iconindicators/appindicators/releases/download/1.4/indicatortest-1.0.21-py3-none-any.whl && \
    deactivate && \
    . $(ls -d ${venv}/lib/python3.* | head -1)/site-packages/${indicator}/platform/linux/install.sh ${venv}
    ```
</details>

<details><summary><b>Linux Mint Cinnamon 21 | Linux Mint Cinnamon 22 | Ubuntu Budgie 24.04 | Ubuntu MATE 24.04 | Ubuntu Unity 24.04 | Xubuntu 24.04</b></summary>

1. Install operating system packages:

    ```
    sudo apt-get -y install calendar fortune-mod fortunes gir1.2-ayatanaappindicator3-0.1 libcairo2-dev libgirepository1.0-dev libnotify-bin pulseaudio-utils python3-pip python3-venv wl-clipboard wmctrl
    ```

1. Create a `Python3` virtual environment at `$HOME/.local/venv_indicators` and install `indicatortest`, including icons, .desktop and run script:
    ```
    indicator=indicatortest && \
    venv=$HOME/.local/venv_indicators && \
    if [ ! -d ${venv} ]; then python3 -m venv ${venv}; fi && \
    . ${venv}/bin/activate && \
    python3 -m pip install --upgrade PyGObject\<=3.50.0 https://github.com/iconindicators/appindicators/releases/download/1.4/indicatortest-1.0.21-py3-none-any.whl && \
    deactivate && \
    . $(ls -d ${venv}/lib/python3.* | head -1)/site-packages/${indicator}/platform/linux/install.sh ${venv}
    ```
</details>

<details><summary><b>Lubuntu 26.04</b></summary>

1. Install operating system packages:

    ```
    sudo apt-get -y install calendar fortune-mod fortunes gir1.2-ayatanaappindicator3-0.1 gir1.2-webkit2-4.1 libcairo2-dev libgirepository-2.0-dev libnotify-bin python3-pip python3-venv wl-clipboard wmctrl
    ```

1. Create a `Python3` virtual environment at `$HOME/.local/venv_indicators` and install `indicatortest`, including icons, .desktop and run script:
    ```
    indicator=indicatortest && \
    venv=$HOME/.local/venv_indicators && \
    if [ ! -d ${venv} ]; then python3 -m venv ${venv}; fi && \
    . ${venv}/bin/activate && \
    python3 -m pip install --upgrade PyGObject https://github.com/iconindicators/appindicators/releases/download/1.4/indicatortest-1.0.21-py3-none-any.whl && \
    deactivate && \
    . $(ls -d ${venv}/lib/python3.* | head -1)/site-packages/${indicator}/platform/linux/install.sh ${venv}
    ```
1. To locate windows and activate, install the extension [Activate Window By Title](https://extensions.gnome.org/extension/5021/activate-window-by-title).

</details>

<details><summary><b>Manjaro 26 Gnome</b></summary>

1. Install operating system packages:

    ```
    sudo pacman -S --noconfirm cairo fortune-mod gcc libayatana-appindicator pkgconf wl-clipboard
    ```

1. Create a `Python3` virtual environment at `$HOME/.local/venv_indicators` and install `indicatortest`, including icons, .desktop and run script:
    ```
    indicator=indicatortest && \
    venv=$HOME/.local/venv_indicators && \
    if [ ! -d ${venv} ]; then python3 -m venv ${venv}; fi && \
    . ${venv}/bin/activate && \
    python3 -m pip install --upgrade PyGObject https://github.com/iconindicators/appindicators/releases/download/1.4/indicatortest-1.0.21-py3-none-any.whl && \
    deactivate && \
    . $(ls -d ${venv}/lib/python3.* | head -1)/site-packages/${indicator}/platform/linux/install.sh ${venv}
    ```
</details>

<details><summary><b>openSUSE Tumbleweed</b></summary>

1. Install operating system packages:

    ```
    sudo zypper install -y cairo-devel fortune gcc gobject-introspection-devel python3-devel typelib-1_0-AyatanaAppIndicator3-0_1 wl-clipboard
    ```

1. Create a `Python3` virtual environment at `$HOME/.local/venv_indicators` and install `indicatortest`, including icons, .desktop and run script:
    ```
    indicator=indicatortest && \
    venv=$HOME/.local/venv_indicators && \
    if [ ! -d ${venv} ]; then python3 -m venv ${venv}; fi && \
    . ${venv}/bin/activate && \
    python3 -m pip install --upgrade PyGObject https://github.com/iconindicators/appindicators/releases/download/1.4/indicatortest-1.0.21-py3-none-any.whl && \
    deactivate && \
    . $(ls -d ${venv}/lib/python3.* | head -1)/site-packages/${indicator}/platform/linux/install.sh ${venv}
    ```
1. Install the `GNOME Shell` `AppIndicator and KStatusNotifierItem Support` [extension](https://extensions.gnome.org/extension/615/appindicator-support).

1. To locate windows and activate, install the extension [Activate Window By Title](https://extensions.gnome.org/extension/5021/activate-window-by-title).

</details>

<details><summary><b>Ubuntu 22.04</b></summary>

1. Install operating system packages:

    ```
    sudo apt-get -y install calendar fortune-mod fortunes gir1.2-ayatanaappindicator3-0.1 gir1.2-webkit2-4.1 libcairo2-dev libgirepository1.0-dev libnotify-bin pulseaudio-utils python3-pip python3-venv wl-clipboard wmctrl
    ```

1. Create a `Python3` virtual environment at `$HOME/.local/venv_indicators` and install `indicatortest`, including icons, .desktop and run script:
    ```
    indicator=indicatortest && \
    venv=$HOME/.local/venv_indicators && \
    if [ ! -d ${venv} ]; then python3 -m venv ${venv}; fi && \
    . ${venv}/bin/activate && \
    python3 -m pip install --upgrade PyGObject\<=3.50.0 https://github.com/iconindicators/appindicators/releases/download/1.4/indicatortest-1.0.21-py3-none-any.whl && \
    deactivate && \
    . $(ls -d ${venv}/lib/python3.* | head -1)/site-packages/${indicator}/platform/linux/install.sh ${venv}
    ```
1. To locate windows and activate, install the extension [Activate Window By Title](https://extensions.gnome.org/extension/5021/activate-window-by-title).

</details>

<details><summary><b>Ubuntu 24.04</b></summary>

1. Install operating system packages:

    ```
    sudo apt-get -y install calendar fortune-mod fortunes gir1.2-ayatanaappindicator3-0.1 libcairo2-dev libgirepository1.0-dev libnotify-bin pulseaudio-utils python3-pip python3-venv wl-clipboard wmctrl
    ```

1. Create a `Python3` virtual environment at `$HOME/.local/venv_indicators` and install `indicatortest`, including icons, .desktop and run script:
    ```
    indicator=indicatortest && \
    venv=$HOME/.local/venv_indicators && \
    if [ ! -d ${venv} ]; then python3 -m venv ${venv}; fi && \
    . ${venv}/bin/activate && \
    python3 -m pip install --upgrade PyGObject\<=3.50.0 https://github.com/iconindicators/appindicators/releases/download/1.4/indicatortest-1.0.21-py3-none-any.whl && \
    deactivate && \
    . $(ls -d ${venv}/lib/python3.* | head -1)/site-packages/${indicator}/platform/linux/install.sh ${venv}
    ```
1. To locate windows and activate, install the extension [Activate Window By Title](https://extensions.gnome.org/extension/5021/activate-window-by-title).

</details>

<details><summary><b>Ubuntu 26.04</b></summary>

1. Install operating system packages:

    ```
    sudo apt-get -y install calendar fortune-mod fortunes gir1.2-ayatanaappindicator3-0.1 libcairo2-dev libgirepository-2.0-dev libnotify-bin python3-pip python3-venv wl-clipboard
    ```

1. Create a `Python3` virtual environment at `$HOME/.local/venv_indicators` and install `indicatortest`, including icons, .desktop and run script:
    ```
    indicator=indicatortest && \
    venv=$HOME/.local/venv_indicators && \
    if [ ! -d ${venv} ]; then python3 -m venv ${venv}; fi && \
    . ${venv}/bin/activate && \
    python3 -m pip install --upgrade PyGObject https://github.com/iconindicators/appindicators/releases/download/1.4/indicatortest-1.0.21-py3-none-any.whl && \
    deactivate && \
    . $(ls -d ${venv}/lib/python3.* | head -1)/site-packages/${indicator}/platform/linux/install.sh ${venv}
    ```
1. To locate windows and activate, install the extension [Activate Window By Title](https://extensions.gnome.org/extension/5021/activate-window-by-title).

</details>

<details><summary><b>Ubuntu Budgie 26.04</b></summary>

1. Install operating system packages:

    ```
    sudo apt-get -y install calendar fortune-mod fortunes gir1.2-ayatanaappindicator3-0.1 libcairo2-dev libgirepository-2.0-dev libnotify-bin python3-pip python3-venv wl-clipboard wlrctl
    ```

1. Create a `Python3` virtual environment at `$HOME/.local/venv_indicators` and install `indicatortest`, including icons, .desktop and run script:
    ```
    indicator=indicatortest && \
    venv=$HOME/.local/venv_indicators && \
    if [ ! -d ${venv} ]; then python3 -m venv ${venv}; fi && \
    . ${venv}/bin/activate && \
    python3 -m pip install --upgrade PyGObject https://github.com/iconindicators/appindicators/releases/download/1.4/indicatortest-1.0.21-py3-none-any.whl && \
    deactivate && \
    . $(ls -d ${venv}/lib/python3.* | head -1)/site-packages/${indicator}/platform/linux/install.sh ${venv}
    ```
</details>

<details><summary><b>Ubuntu Cinnamon 26.04</b></summary>

1. Install operating system packages:

    ```
    sudo apt-get -y install calendar fortune-mod fortunes gir1.2-ayatanaappindicator3-0.1 libcairo2-dev libgirepository-2.0-dev libnotify-bin python3-pip python3-venv wl-clipboard wmctrl
    ```

1. Create a `Python3` virtual environment at `$HOME/.local/venv_indicators` and install `indicatortest`, including icons, .desktop and run script:
    ```
    indicator=indicatortest && \
    venv=$HOME/.local/venv_indicators && \
    if [ ! -d ${venv} ]; then python3 -m venv ${venv}; fi && \
    . ${venv}/bin/activate && \
    python3 -m pip install --upgrade PyGObject https://github.com/iconindicators/appindicators/releases/download/1.4/indicatortest-1.0.21-py3-none-any.whl && \
    deactivate && \
    . $(ls -d ${venv}/lib/python3.* | head -1)/site-packages/${indicator}/platform/linux/install.sh ${venv}
    ```
</details>

<details><summary><b>Xubuntu 26.04</b></summary>

1. Install operating system packages:

    ```
    sudo apt-get -y install calendar fortune-mod fortunes gir1.2-ayatanaappindicator3-0.1 gir1.2-notify-0.7 gir1.2-webkit2-4.1 libcairo2-dev libgirepository-2.0-dev libnotify-bin python3-pip python3-venv wl-clipboard wmctrl
    ```

1. Create a `Python3` virtual environment at `$HOME/.local/venv_indicators` and install `indicatortest`, including icons, .desktop and run script:
    ```
    indicator=indicatortest && \
    venv=$HOME/.local/venv_indicators && \
    if [ ! -d ${venv} ]; then python3 -m venv ${venv}; fi && \
    . ${venv}/bin/activate && \
    python3 -m pip install --upgrade PyGObject https://github.com/iconindicators/appindicators/releases/download/1.4/indicatortest-1.0.21-py3-none-any.whl && \
    deactivate && \
    . $(ls -d ${venv}/lib/python3.* | head -1)/site-packages/${indicator}/platform/linux/install.sh ${venv}
    ```
</details>



---
Usage
-----

To run `indicatortest`, press the `Super` key to show the applications overlay (or similar), type `test` into the search bar and the icon should be present for you to select.  If the icon does not appear, or appears as generic or broken, you may have to log out / in (or restart).

Alternatively, to run from the terminal:

```. $HOME/.local/bin/indicatortest.sh```



---
Cache / Config / Log
--------------------

During the course of normal operation, the indicator may write to the cache at `$HOME/.cache/indicatortest` and/or the config at `$HOME/.config/indicatortest`.

In the event an error occurs, a log file should be written to `$HOME/indicatortest.log`.  Running the indicator from the terminal (refer to the previous section `Usage`) should show any warnings/errors which do not appear in the log.



---
Limitations
-----------

- `ICEWM`: Notifications are unsupported.
- `ICEWM`: The icon label and icon tooltip are unsupported.
- `KDE`: Mouse wheel scroll over icon is unsupported.
- `KDE`: The icon label is unsupported; the icon tooltip is used in lieu where available.
- `Kubuntu 24.04`: No autostart.
- `LXQt`: Commands cannot be sent to `qterminal` with version < `1.2.0` as the arguments are not [preserved](https://github.com/lxqt/qterminal/issues/335). Install `gnome-terminal` as a workaround.
- `LXQt`: The icon cannot be changed once set.
- `LXQt`: The icon label is unsupported; icon tooltip shows the indicator filename (effectively unsupported).
- `Manjaro 24`: Does not contain the `calendar` command.
- `Manjaro 24`: No autostart.
- `Manjaro 25`: Does not contain the `calendar` command.
- `Manjaro 25`: No autostart.
- `openSUSE Tumbleweed`: Does not contain the `calendar` command.
- `Wayland`: The command `wmctrl` is unsupported.
- `X-Cinnamon`: The icon disappears when changed from that originally set, leaving a blank space.
- `X-Cinnamon`: The icon label is unsupported; the icon tooltip is used in lieu.
- `XFCE`: The icon label is unsupported; the icon tooltip is used in lieu.



---
Uninstall
---------

<details><summary><b>Debian 12</b></summary>

1. Uninstall operating system packages:

    ```
    sudo apt-get -y remove calendar fortune-mod fortunes gir1.2-ayatanaappindicator3-0.1 gnome-shell-extension-appindicator libcairo2-dev libgirepository1.0-dev libnotify-bin pulseaudio-utils python3-pip python3-venv wl-clipboard wmctrl
    ```

1. Uninstall the indicator from the `Python3` virtual environment, including icons, .desktop and run script:
    ```
    indicator=indicatortest && \
    venv=$HOME/.local/venv_indicators && \
    $(ls -d ${venv}/lib/python3.* | head -1)/site-packages/${indicator}/platform/linux/uninstall.sh && \
    . ${venv}/bin/activate && \
    python3 -m pip uninstall --yes ${indicator} && \
    count=$(python3 -m pip --disable-pip-version-check list | grep -o "indicator" | wc -l) && \
    deactivate && \
    if [ "$count" -eq "0" ]; then rm -f -r ${venv}; fi 
    ```

    The configuration directory `$HOME/.config/indicatortest` will not be deleted.

    The cache directory `$HOME/.cache/indicatortest` will be deleted.

    If no other indicators remain installed, the virtual environment will be deleted.

1. The `GNOME Shell` `Activate Window By Title` extension may be turned [off](https://extensions.gnome.org/extension/615/appindicator-support) if no longer in use by other indicators.

</details>

<details><summary><b>Debian 13</b></summary>

1. Uninstall operating system packages:

    ```
    sudo apt-get -y remove calendar fortune-mod fortunes gir1.2-ayatanaappindicator3-0.1 gnome-shell-extension-appindicator libcairo2-dev libgirepository-2.0-dev libnotify-bin python3-pip python3-venv wl-clipboard wmctrl
    ```

1. Uninstall the indicator from the `Python3` virtual environment, including icons, .desktop and run script:
    ```
    indicator=indicatortest && \
    venv=$HOME/.local/venv_indicators && \
    $(ls -d ${venv}/lib/python3.* | head -1)/site-packages/${indicator}/platform/linux/uninstall.sh && \
    . ${venv}/bin/activate && \
    python3 -m pip uninstall --yes ${indicator} && \
    count=$(python3 -m pip --disable-pip-version-check list | grep -o "indicator" | wc -l) && \
    deactivate && \
    if [ "$count" -eq "0" ]; then rm -f -r ${venv}; fi 
    ```

    The configuration directory `$HOME/.config/indicatortest` will not be deleted.

    The cache directory `$HOME/.cache/indicatortest` will be deleted.

    If no other indicators remain installed, the virtual environment will be deleted.

1. The `GNOME Shell` `Activate Window By Title` extension may be turned [off](https://extensions.gnome.org/extension/615/appindicator-support) if no longer in use by other indicators.

</details>

<details><summary><b>Fedora 43 | Fedora 44</b></summary>

1. Uninstall operating system packages:

    ```
    sudo dnf -y remove cairo-gobject-devel calendar fortune-mod gcc gobject-introspection-devel libappindicator-gtk3 python3-devel python3-pip wl-clipboard
    ```

1. Uninstall the indicator from the `Python3` virtual environment, including icons, .desktop and run script:
    ```
    indicator=indicatortest && \
    venv=$HOME/.local/venv_indicators && \
    $(ls -d ${venv}/lib/python3.* | head -1)/site-packages/${indicator}/platform/linux/uninstall.sh && \
    . ${venv}/bin/activate && \
    python3 -m pip uninstall --yes ${indicator} && \
    count=$(python3 -m pip --disable-pip-version-check list | grep -o "indicator" | wc -l) && \
    deactivate && \
    if [ "$count" -eq "0" ]; then rm -f -r ${venv}; fi 
    ```

    The configuration directory `$HOME/.config/indicatortest` will not be deleted.

    The cache directory `$HOME/.cache/indicatortest` will be deleted.

    If no other indicators remain installed, the virtual environment will be deleted.

1. The `GNOME Shell` `AppIndicator and KStatusNotifierItem Support` extension may be turned [off](https://extensions.gnome.org/extension/615/appindicator-support) if no longer in use by other indicators.

1. The `GNOME Shell` `Activate Window By Title` extension may be turned [off](https://extensions.gnome.org/extension/615/appindicator-support) if no longer in use by other indicators.

</details>

<details><summary><b>Kubuntu 24.04 | Lubuntu 24.04</b></summary>

1. Uninstall operating system packages:

    ```
    sudo apt-get -y remove calendar fortune-mod fortunes gir1.2-ayatanaappindicator3-0.1 gir1.2-webkit2-4.1 libcairo2-dev libgirepository1.0-dev libnotify-bin pulseaudio-utils python3-pip python3-venv wl-clipboard wmctrl
    ```

1. Uninstall the indicator from the `Python3` virtual environment, including icons, .desktop and run script:
    ```
    indicator=indicatortest && \
    venv=$HOME/.local/venv_indicators && \
    $(ls -d ${venv}/lib/python3.* | head -1)/site-packages/${indicator}/platform/linux/uninstall.sh && \
    . ${venv}/bin/activate && \
    python3 -m pip uninstall --yes ${indicator} && \
    count=$(python3 -m pip --disable-pip-version-check list | grep -o "indicator" | wc -l) && \
    deactivate && \
    if [ "$count" -eq "0" ]; then rm -f -r ${venv}; fi 
    ```

    The configuration directory `$HOME/.config/indicatortest` will not be deleted.

    The cache directory `$HOME/.cache/indicatortest` will be deleted.

    If no other indicators remain installed, the virtual environment will be deleted.

</details>

<details><summary><b>Kubuntu 26.04</b></summary>

1. Uninstall operating system packages:

    ```
    sudo apt-get -y remove calendar fortune-mod fortunes gir1.2-ayatanaappindicator3-0.1 gir1.2-webkit2-4.1 libcairo2-dev libgirepository-2.0-dev libnotify-bin python3-pip python3-venv wl-clipboard
    ```

1. Uninstall the indicator from the `Python3` virtual environment, including icons, .desktop and run script:
    ```
    indicator=indicatortest && \
    venv=$HOME/.local/venv_indicators && \
    $(ls -d ${venv}/lib/python3.* | head -1)/site-packages/${indicator}/platform/linux/uninstall.sh && \
    . ${venv}/bin/activate && \
    python3 -m pip uninstall --yes ${indicator} && \
    count=$(python3 -m pip --disable-pip-version-check list | grep -o "indicator" | wc -l) && \
    deactivate && \
    if [ "$count" -eq "0" ]; then rm -f -r ${venv}; fi 
    ```

    The configuration directory `$HOME/.config/indicatortest` will not be deleted.

    The cache directory `$HOME/.cache/indicatortest` will be deleted.

    If no other indicators remain installed, the virtual environment will be deleted.

</details>

<details><summary><b>Linux Mint Cinnamon 21 | Linux Mint Cinnamon 22 | Ubuntu Budgie 24.04 | Ubuntu MATE 24.04 | Ubuntu Unity 24.04 | Xubuntu 24.04</b></summary>

1. Uninstall operating system packages:

    ```
    sudo apt-get -y remove calendar fortune-mod fortunes gir1.2-ayatanaappindicator3-0.1 libcairo2-dev libgirepository1.0-dev libnotify-bin pulseaudio-utils python3-pip python3-venv wl-clipboard wmctrl
    ```

1. Uninstall the indicator from the `Python3` virtual environment, including icons, .desktop and run script:
    ```
    indicator=indicatortest && \
    venv=$HOME/.local/venv_indicators && \
    $(ls -d ${venv}/lib/python3.* | head -1)/site-packages/${indicator}/platform/linux/uninstall.sh && \
    . ${venv}/bin/activate && \
    python3 -m pip uninstall --yes ${indicator} && \
    count=$(python3 -m pip --disable-pip-version-check list | grep -o "indicator" | wc -l) && \
    deactivate && \
    if [ "$count" -eq "0" ]; then rm -f -r ${venv}; fi 
    ```

    The configuration directory `$HOME/.config/indicatortest` will not be deleted.

    The cache directory `$HOME/.cache/indicatortest` will be deleted.

    If no other indicators remain installed, the virtual environment will be deleted.

</details>

<details><summary><b>Lubuntu 26.04</b></summary>

1. Uninstall operating system packages:

    ```
    sudo apt-get -y remove calendar fortune-mod fortunes gir1.2-ayatanaappindicator3-0.1 gir1.2-webkit2-4.1 libcairo2-dev libgirepository-2.0-dev libnotify-bin python3-pip python3-venv wl-clipboard wmctrl
    ```

1. Uninstall the indicator from the `Python3` virtual environment, including icons, .desktop and run script:
    ```
    indicator=indicatortest && \
    venv=$HOME/.local/venv_indicators && \
    $(ls -d ${venv}/lib/python3.* | head -1)/site-packages/${indicator}/platform/linux/uninstall.sh && \
    . ${venv}/bin/activate && \
    python3 -m pip uninstall --yes ${indicator} && \
    count=$(python3 -m pip --disable-pip-version-check list | grep -o "indicator" | wc -l) && \
    deactivate && \
    if [ "$count" -eq "0" ]; then rm -f -r ${venv}; fi 
    ```

    The configuration directory `$HOME/.config/indicatortest` will not be deleted.

    The cache directory `$HOME/.cache/indicatortest` will be deleted.

    If no other indicators remain installed, the virtual environment will be deleted.

1. The `GNOME Shell` `Activate Window By Title` extension may be turned [off](https://extensions.gnome.org/extension/615/appindicator-support) if no longer in use by other indicators.

</details>

<details><summary><b>Manjaro 26 Gnome</b></summary>

1. Uninstall operating system packages:

    ```
    sudo pacman -R --noconfirm cairo fortune-mod gcc libayatana-appindicator pkgconf wl-clipboard
    ```

1. Uninstall the indicator from the `Python3` virtual environment, including icons, .desktop and run script:
    ```
    indicator=indicatortest && \
    venv=$HOME/.local/venv_indicators && \
    $(ls -d ${venv}/lib/python3.* | head -1)/site-packages/${indicator}/platform/linux/uninstall.sh && \
    . ${venv}/bin/activate && \
    python3 -m pip uninstall --yes ${indicator} && \
    count=$(python3 -m pip --disable-pip-version-check list | grep -o "indicator" | wc -l) && \
    deactivate && \
    if [ "$count" -eq "0" ]; then rm -f -r ${venv}; fi 
    ```

    The configuration directory `$HOME/.config/indicatortest` will not be deleted.

    The cache directory `$HOME/.cache/indicatortest` will be deleted.

    If no other indicators remain installed, the virtual environment will be deleted.

</details>

<details><summary><b>openSUSE Tumbleweed</b></summary>

1. Uninstall operating system packages:

    ```
    sudo zypper remove -y cairo-devel fortune gcc gobject-introspection-devel python3-devel typelib-1_0-AyatanaAppIndicator3-0_1 wl-clipboard
    ```

1. Uninstall the indicator from the `Python3` virtual environment, including icons, .desktop and run script:
    ```
    indicator=indicatortest && \
    venv=$HOME/.local/venv_indicators && \
    $(ls -d ${venv}/lib/python3.* | head -1)/site-packages/${indicator}/platform/linux/uninstall.sh && \
    . ${venv}/bin/activate && \
    python3 -m pip uninstall --yes ${indicator} && \
    count=$(python3 -m pip --disable-pip-version-check list | grep -o "indicator" | wc -l) && \
    deactivate && \
    if [ "$count" -eq "0" ]; then rm -f -r ${venv}; fi 
    ```

    The configuration directory `$HOME/.config/indicatortest` will not be deleted.

    The cache directory `$HOME/.cache/indicatortest` will be deleted.

    If no other indicators remain installed, the virtual environment will be deleted.

1. The `GNOME Shell` `AppIndicator and KStatusNotifierItem Support` extension may be turned [off](https://extensions.gnome.org/extension/615/appindicator-support) if no longer in use by other indicators.

1. The `GNOME Shell` `Activate Window By Title` extension may be turned [off](https://extensions.gnome.org/extension/615/appindicator-support) if no longer in use by other indicators.

</details>

<details><summary><b>Ubuntu 22.04</b></summary>

1. Uninstall operating system packages:

    ```
    sudo apt-get -y remove calendar fortune-mod fortunes gir1.2-ayatanaappindicator3-0.1 gir1.2-webkit2-4.1 libcairo2-dev libgirepository1.0-dev libnotify-bin pulseaudio-utils python3-pip python3-venv wl-clipboard wmctrl
    ```

1. Uninstall the indicator from the `Python3` virtual environment, including icons, .desktop and run script:
    ```
    indicator=indicatortest && \
    venv=$HOME/.local/venv_indicators && \
    $(ls -d ${venv}/lib/python3.* | head -1)/site-packages/${indicator}/platform/linux/uninstall.sh && \
    . ${venv}/bin/activate && \
    python3 -m pip uninstall --yes ${indicator} && \
    count=$(python3 -m pip --disable-pip-version-check list | grep -o "indicator" | wc -l) && \
    deactivate && \
    if [ "$count" -eq "0" ]; then rm -f -r ${venv}; fi 
    ```

    The configuration directory `$HOME/.config/indicatortest` will not be deleted.

    The cache directory `$HOME/.cache/indicatortest` will be deleted.

    If no other indicators remain installed, the virtual environment will be deleted.

1. The `GNOME Shell` `Activate Window By Title` extension may be turned [off](https://extensions.gnome.org/extension/615/appindicator-support) if no longer in use by other indicators.

</details>

<details><summary><b>Ubuntu 24.04</b></summary>

1. Uninstall operating system packages:

    ```
    sudo apt-get -y remove calendar fortune-mod fortunes gir1.2-ayatanaappindicator3-0.1 libcairo2-dev libgirepository1.0-dev libnotify-bin pulseaudio-utils python3-pip python3-venv wl-clipboard wmctrl
    ```

1. Uninstall the indicator from the `Python3` virtual environment, including icons, .desktop and run script:
    ```
    indicator=indicatortest && \
    venv=$HOME/.local/venv_indicators && \
    $(ls -d ${venv}/lib/python3.* | head -1)/site-packages/${indicator}/platform/linux/uninstall.sh && \
    . ${venv}/bin/activate && \
    python3 -m pip uninstall --yes ${indicator} && \
    count=$(python3 -m pip --disable-pip-version-check list | grep -o "indicator" | wc -l) && \
    deactivate && \
    if [ "$count" -eq "0" ]; then rm -f -r ${venv}; fi 
    ```

    The configuration directory `$HOME/.config/indicatortest` will not be deleted.

    The cache directory `$HOME/.cache/indicatortest` will be deleted.

    If no other indicators remain installed, the virtual environment will be deleted.

1. The `GNOME Shell` `Activate Window By Title` extension may be turned [off](https://extensions.gnome.org/extension/615/appindicator-support) if no longer in use by other indicators.

</details>

<details><summary><b>Ubuntu 26.04</b></summary>

1. Uninstall operating system packages:

    ```
    sudo apt-get -y remove calendar fortune-mod fortunes gir1.2-ayatanaappindicator3-0.1 libcairo2-dev libgirepository-2.0-dev libnotify-bin python3-pip python3-venv wl-clipboard
    ```

1. Uninstall the indicator from the `Python3` virtual environment, including icons, .desktop and run script:
    ```
    indicator=indicatortest && \
    venv=$HOME/.local/venv_indicators && \
    $(ls -d ${venv}/lib/python3.* | head -1)/site-packages/${indicator}/platform/linux/uninstall.sh && \
    . ${venv}/bin/activate && \
    python3 -m pip uninstall --yes ${indicator} && \
    count=$(python3 -m pip --disable-pip-version-check list | grep -o "indicator" | wc -l) && \
    deactivate && \
    if [ "$count" -eq "0" ]; then rm -f -r ${venv}; fi 
    ```

    The configuration directory `$HOME/.config/indicatortest` will not be deleted.

    The cache directory `$HOME/.cache/indicatortest` will be deleted.

    If no other indicators remain installed, the virtual environment will be deleted.

1. The `GNOME Shell` `Activate Window By Title` extension may be turned [off](https://extensions.gnome.org/extension/615/appindicator-support) if no longer in use by other indicators.

</details>

<details><summary><b>Ubuntu Budgie 26.04</b></summary>

1. Uninstall operating system packages:

    ```
    sudo apt-get -y remove calendar fortune-mod fortunes gir1.2-ayatanaappindicator3-0.1 libcairo2-dev libgirepository-2.0-dev libnotify-bin python3-pip python3-venv wl-clipboard wlrctl
    ```

1. Uninstall the indicator from the `Python3` virtual environment, including icons, .desktop and run script:
    ```
    indicator=indicatortest && \
    venv=$HOME/.local/venv_indicators && \
    $(ls -d ${venv}/lib/python3.* | head -1)/site-packages/${indicator}/platform/linux/uninstall.sh && \
    . ${venv}/bin/activate && \
    python3 -m pip uninstall --yes ${indicator} && \
    count=$(python3 -m pip --disable-pip-version-check list | grep -o "indicator" | wc -l) && \
    deactivate && \
    if [ "$count" -eq "0" ]; then rm -f -r ${venv}; fi 
    ```

    The configuration directory `$HOME/.config/indicatortest` will not be deleted.

    The cache directory `$HOME/.cache/indicatortest` will be deleted.

    If no other indicators remain installed, the virtual environment will be deleted.

</details>

<details><summary><b>Ubuntu Cinnamon 26.04</b></summary>

1. Uninstall operating system packages:

    ```
    sudo apt-get -y remove calendar fortune-mod fortunes gir1.2-ayatanaappindicator3-0.1 libcairo2-dev libgirepository-2.0-dev libnotify-bin python3-pip python3-venv wl-clipboard wmctrl
    ```

1. Uninstall the indicator from the `Python3` virtual environment, including icons, .desktop and run script:
    ```
    indicator=indicatortest && \
    venv=$HOME/.local/venv_indicators && \
    $(ls -d ${venv}/lib/python3.* | head -1)/site-packages/${indicator}/platform/linux/uninstall.sh && \
    . ${venv}/bin/activate && \
    python3 -m pip uninstall --yes ${indicator} && \
    count=$(python3 -m pip --disable-pip-version-check list | grep -o "indicator" | wc -l) && \
    deactivate && \
    if [ "$count" -eq "0" ]; then rm -f -r ${venv}; fi 
    ```

    The configuration directory `$HOME/.config/indicatortest` will not be deleted.

    The cache directory `$HOME/.cache/indicatortest` will be deleted.

    If no other indicators remain installed, the virtual environment will be deleted.

</details>

<details><summary><b>Xubuntu 26.04</b></summary>

1. Uninstall operating system packages:

    ```
    sudo apt-get -y remove calendar fortune-mod fortunes gir1.2-ayatanaappindicator3-0.1 gir1.2-notify-0.7 gir1.2-webkit2-4.1 libcairo2-dev libgirepository-2.0-dev libnotify-bin python3-pip python3-venv wl-clipboard wmctrl
    ```

1. Uninstall the indicator from the `Python3` virtual environment, including icons, .desktop and run script:
    ```
    indicator=indicatortest && \
    venv=$HOME/.local/venv_indicators && \
    $(ls -d ${venv}/lib/python3.* | head -1)/site-packages/${indicator}/platform/linux/uninstall.sh && \
    . ${venv}/bin/activate && \
    python3 -m pip uninstall --yes ${indicator} && \
    count=$(python3 -m pip --disable-pip-version-check list | grep -o "indicator" | wc -l) && \
    deactivate && \
    if [ "$count" -eq "0" ]; then rm -f -r ${venv}; fi 
    ```

    The configuration directory `$HOME/.config/indicatortest` will not be deleted.

    The cache directory `$HOME/.cache/indicatortest` will be deleted.

    If no other indicators remain installed, the virtual environment will be deleted.

</details>



---
License
-------

This project in its entirety is licensed under the terms of the GNU General Public License v3.0 license.

Copyright 2016-2026 Bernard Giannetti.
