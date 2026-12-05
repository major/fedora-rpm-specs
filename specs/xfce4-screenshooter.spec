# Review at https://bugzilla.redhat.com/show_bug.cgi?id=478659
# Successor of the xfce4-screenshooter-plugin, which was reviewed at
# https://bugzilla.redhat.com/bugzilla/show_bug.cgi?id=179202

%global minorversion 1.11
%global xfceversion 4.20

Name:           xfce4-screenshooter
Version:        1.11.4
Release:        %autorelease
Summary:        Screenshot utility for the Xfce desktop

License:        GPL-2.0-or-later
URL:            https://goodies.xfce.org/projects/applications/%{name}
Source0:        https://archive.xfce.org/src/apps/%{name}/%{minorversion}/%{name}-%{version}.tar.xz

BuildRequires:  desktop-file-utils
BuildRequires:  exo-devel
BuildRequires:  gcc
BuildRequires:  gtk3-devel
BuildRequires:  gtk-layer-shell-devel
BuildRequires:  libX11-devel >= 1.6.7
BuildRequires:  libXext-devel >= 1.0.0
BuildRequires:  libXi-devel >= 1.7.8
BuildRequires:  libXfixes-devel >= 4.0.0
BuildRequires:  libappstream-glib
BuildRequires:  libxfce4ui-devel >= %{xfceversion}
BuildRequires:  libxfce4util-devel
BuildRequires:  meson
BuildRequires:  wayland-devel >= 1.20
BuildRequires:  wayland-protocols-devel >= 1.37
BuildRequires:  xfce4-panel-devel >= %{xfceversion}
BuildRequires:  xfconf-devel

%description
The Xfce Screenshooter utility allows you to capture the entire screen, the 
active window or a selected region. You can set the delay that elapses before 
the screenshot is taken and the action that will be done with the screenshot: 
save it to a PNG file, copy it to the clipboard, or open it using another 
application.

%package        plugin
Summary:        Screenshot utility for the Xfce panel
Requires:       xfce4-panel >= %{xfceversion}
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description    plugin
The Xfce Screenshooter plugin allows you to take screenshots from the Xfce 
panel.


%prep
%autosetup

# KDE and GNOME have their own screenshot utils
echo "NotShowIn=KDE;GNOME;" >> src/xfce4-screenshooter.desktop.in.in

%build
%meson
%meson_build


%check
# Upstream test suite (test/test.sh) requires a running X session
# (xfwm4, xdotool, xrandr, ImageMagick) and cannot run in a mock chroot.


%install
%meson_install

# Remove non-standard hye locale to prevent invalid-lc-messages-dir rpmlint error
rm -rf %{buildroot}%{_datadir}/locale/hye

%find_lang %{name}

desktop-file-install \
        --dir %{buildroot}%{_datadir}/applications \
        --delete-original \
        %{buildroot}%{_datadir}/applications/%{name}.desktop

appstream-util validate-relax --nonet %{buildroot}/%{_datadir}/metainfo/*.appdata.xml

%files -f %{name}.lang
%doc AUTHORS NEWS TODO
%license COPYING
%{_bindir}/%{name}
%{_datadir}/applications/%{name}.desktop
%{_datadir}/icons/hicolor/*/apps/org.xfce*screenshooter*
%{_datadir}/metainfo/xfce4-screenshooter.appdata.xml


%files plugin
%{_libdir}/xfce4/panel/plugins/*.so
%{_datadir}/xfce4/panel/plugins/*.desktop


%changelog
%autochangelog
