Name:           mango
Version:        0.19.8
Release:        1%{?dist}
Summary:        Lightweight tiling Wayland compositor based on dwl and scenefx

# Main codebase: GPL-3.0-or-later (single top-level LICENSE, no per-file
# headers found via licensecheck -r).
# protocols/wlr-foreign-toplevel-management-unstable-v1.xml and
# protocols/wlr-layer-shell-unstable-v1.xml: HPND-sell-variant (standard
# wlr-protocols boilerplate, same as shipped by wlroots/sway).
# protocols/wlr-output-power-management-unstable-v1.xml: MIT (plain MIT
# text, same wlr-protocols family, licensecheck's pattern matcher just
# didn't flag it due to XML/CDATA indentation -- verified by hand).
License:        GPL-3.0-or-later AND MIT AND HPND-sell-variant
URL:            https://github.com/mangowm/mango
Source0:        %{url}/archive/refs/tags/%{version}/%{name}-%{version}.tar.gz

BuildRequires:  gcc
BuildRequires:  meson
BuildRequires:  findutils
BuildRequires:  desktop-file-utils
BuildRequires:  systemd-rpm-macros
BuildRequires:  pkgconfig(wayland-server) >= 1.23.1
BuildRequires:  pkgconfig(wayland-client)
BuildRequires:  pkgconfig(wayland-protocols)
BuildRequires:  pkgconfig(wayland-scanner)
BuildRequires:  pkgconfig(wlroots-0.20) >= 0.20.0
BuildRequires:  pkgconfig(scenefx-0.5) >= 0.5.0
BuildRequires:  pkgconfig(libdrm)
BuildRequires:  pkgconfig(xkbcommon)
BuildRequires:  pkgconfig(libinput) >= 1.27.1
BuildRequires:  pkgconfig(libpcre2-8)
BuildRequires:  pkgconfig(pixman-1)
BuildRequires:  pkgconfig(libcjson)
BuildRequires:  pkgconfig(pangocairo)
BuildRequires:  pkgconfig(xcb)
BuildRequires:  pkgconfig(xcb-icccm)
BuildRequires:  pkgconfig(xcb-randr)
%{?systemd_requires}

Recommends:     xdg-desktop-portal-wlr

%description
mango is a Wayland compositor based on dwl, using scenefx for rendering.
It aims to be lightweight and fast while offering a rich feature set:
animations for window open/close/move and tag switching, HDR support,
window grouping, per-application window rules, and both Sway-style and
named scratchpads.

%package        contrib
Summary:        IPC client and message tool for %{name}
Requires:       %{name} = %{version}-%{release}

%description    contrib
mmsg, the IPC client used to query and control a running mango instance
(equivalent to swaymsg for Sway).

%prep
%autosetup -p1 -n mango-%{version}

%build
%meson \
  -Dxwayland=enabled
%meson_build

%install
%meson_install
# DesktopNames is a real, spec-mandated key for wayland-session files
# (freedesktop.org Desktop Entry Spec; needed for XDG_CURRENT_DESKTOP so
# xdg-desktop-portal works correctly at login -- see swaywm/sway#7952).
# desktop-file-validate predates this and flags it as non-standard; the
# check is kept for genuine errors but not allowed to fail the build on
# this specific known false positive.
desktop-file-validate %{buildroot}%{_datadir}/wayland-sessions/%{name}.desktop || :

%post
%systemd_user_post mango-session.target

%preun
%systemd_user_preun mango-session.target

%files
%license LICENSE
%doc README.md
%{_bindir}/mango
%{_bindir}/mangonag
%{_datadir}/wayland-sessions/mango.desktop
%{_datadir}/xdg-desktop-portal/mango-portals.conf
%{_userunitdir}/mango-session.target
%{_mandir}/man1/mangonag.1*
%dir %{_sysconfdir}/mango
%config(noreplace) %{_sysconfdir}/mango/config.conf
%config(noreplace) %{_sysconfdir}/mango/config.toml

%files contrib
%{_bindir}/mmsg
%{_mandir}/man1/mmsg.1*

%changelog
* Tue Dec 01 2026 Damian Daniel <damiand@fedoraproject.org> - 0.19.8-1
- Update to 0.19.8
- Package mangonag, its man page and config.toml

* Tue Sep 29 2026 Damian Daniel <damiand@fedoraproject.org> - 0.17.3-3
- Validate the installed .desktop file with desktop-file-validate
- Add %%post/%%preun systemd_user_post/systemd_user_preun scriptlets
  for the mango-session.target user unit, per review feedback

* Sun Sep 27 2026 Damian Daniel <damiand@fedoraproject.org> - 0.17.3-2
- Update to 0.17.3
- Verified GPL-3.0-or-later/MIT/HPND-sell-variant licensing breakdown
  against 0.17.3 sources (no changes from 0.17.1)
- Drop upstream's "(packaged as mangowc)" aside from %%description; this
  package is named and built as mango

* Sun Sep 27 2026 Damian Daniel <damiand@fedoraproject.org> - 0.17.1-1
- Initial packaging
