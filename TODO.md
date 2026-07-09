# Medium Term

### Test Upcoming Releases
- Debian 14
- Fedora 45
- Manjaro 27
- Ubuntu 28.04


# Long Term

### wmctrl Functionality for indicatortest/indicatorvirtualbox on KDE Wayland
[kdotool](https://github.com/jinliu/kdotool) is a possible candidate, but is not (widely yet) in repositories.


### Deprecation of libayatana-appindicator
When running on Debian 13 and Manjaro 25 (using libgirepository-2.0-dev) get the following:

    libayatana-appindicator-WARNING **:
        libayatana-appindicator is deprecated.
        Please use libayatana-appindicator-glib in newly written code.

There is presently no available package and some searching suggests that perhaps the deprecation message is quite early and package managers for ALL distros are yet to upgrade.

Will need to eventually swap over each distro as it is released with libayatana-appindicator-glib and update the install instructions.


### Migrate to GTK4
May need to continue to run as GTK3 simulataneously.
- https://discourse.gnome.org/t/migrating-gtk3-treestore-to-gtk4-liststore-and-handling-child-rows/12159
- https://stackoverflow.com/questions/73006299/unable-to-get-application-icons-to-display-with-gtk4-under-ubuntu


### Switch indicatorlunar to astroskyfield
- Requires some clean up in regards to satellites, comets, and minor planets.  
- Still extremely slow to compute comets and minor planets, so essentially unusable.
- Install on 32 is at best, difficult, requiring local compilation of pandas/numpy, at worst, virtually impossible.
- Until comets and minor planets computation time is comparable to astropyephem, astroskyfield is in a holding pattern.
- If/when astroskyfield is ready for release, how to handle 32 bit?
  - indicatortide, which also uses pandas/numpy, specifies the user (on 32 bit) ensure operating system packages for compilation are present.  Could do the same for astroskyfield.
  - Could build a wheel for 32 bit which only contains astropyephem and a wheel for 64 bit which only contains astroskyfield.


### Non-symbolic icons
Some distros/desktops do not utilise the GNOME symbolic icon mechanism. Determine which distros/desktops these are and if anything can be done.
