%global forgeurl https://gitlab.com/saalen/ansifilter
Version:        2.25
%forgemeta

%bcond_without  gui
# Fedora has Qt6
# EPEL9+ has Qt6, but RHEL9 and CentOS Stream 9 do not, while their 10 versions do
%if (0%{?rhel} && 0%{?rhel} < 10)
%global qt_ver 5
%global qmake %{_qt5_qmake}
%else
%global qt_ver 6
%global qmake %{_qt6_qmake}
%endif

Name:           ansifilter
Release:        %autorelease
Summary:        ANSI terminal escape code converter
License:        GPL-3.0-or-later
URL:            http://www.andre-simon.de/doku/ansifilter/ansifilter.php
Source0:        http://andre-simon.de/zip/%{name}-%{version}.tar.bz2
Source1:        http://andre-simon.de/zip/%{name}-%{version}.tar.bz2.asc
Source2:        ansifilter.gpg
%if %{with gui}
Source3:        http://www.andre-simon.de/img/af_icon.png
%endif
# Upstream ships io.gitlab.saalen.ansifilter.desktop in the tarball since 2.25;
# no separate Source needed for the desktop file.
ExcludeArch:    %{ix86}

BuildRequires:  desktop-file-utils
BuildRequires:  gcc-c++
BuildRequires:  openpgpverify
BuildRequires:  make
%if %{with gui}
BuildRequires:  qt%{qt_ver}-qtbase-devel
%endif

%description
Ansifilter handles text files containing ANSI terminal escape codes. The
command sequences may be stripped or be interpreted to generate formatted
output (HTML, RTF, TeX, LaTeX, BBCode).

%if %{with gui}
%package        gui
Summary:        GUI for %{name} based on Qt%{qt_ver}

%description    gui
Ansifilter handles text files containing ANSI terminal escape codes. The
command sequences may be stripped or be interpreted to generate formatted
output (HTML, RTF, TeX, LaTeX, BBCode).

This is a GUI of %{name} based on Qt%{qt_ver}.
%endif

%prep
%{openpgpverify} --keyring=%{SOURCE2} --signature=%{SOURCE1} --data=%{SOURCE0}
%autosetup

# CRLF quickfix
find . -type f -exec sed -i 's/\r$//' {} +

%build
# Upstream embeds the cli code in gui so no need to require cli to use GUI
# program, in order to achieve this we need to preserve the objects with -c.
%make_build CXXFLAGS+="%{optflags}" LDFLAGS="%{?__global_ldflags}"

%if %{with gui}
# %%_qt5/6_qmake will respect the redhat-rpm-config
pushd src/qt-gui
%{qmake} ansifilter-gui.pro \
    "QMAKE_CXXFLAGS+=%{optflags}" \
    "QMAKE_LFLAGS+=%{?__global_ldflags}"
%make_build
popd
%endif

%install
%make_install \
    INSTALL_DATA="install -p -m644" \
    INSTALL_PROGRAM="install -p -m755"

%if %{with gui}
%make_install install-gui \
    INSTALL_DATA="install -p -m644" \
    INSTALL_PROGRAM="install -p -m755" \
    DESTDIR=%{buildroot}
# Upstream 2.25 ships its own .desktop (io.gitlab.saalen.ansifilter.desktop)
# installed via `make install-gui`.
install -pDm644 %{S:3} %{buildroot}%{_datadir}/pixmaps/%{name}.png
desktop-file-validate %{buildroot}%{_datadir}/applications/io.gitlab.saalen.ansifilter.desktop
%endif

# Use %%doc and %%license to handle docs.
rm -rf %{buildroot}%{_docdir}/ansifilter

%check
bash src/ci_test.sh

%files
%doc ChangeLog.adoc README.adoc
%license COPYING
%{_bindir}/ansifilter
%{_mandir}/man1/ansifilter.1*
%{_datadir}/bash-completion/completions/ansifilter
%{_datadir}/fish/vendor_completions.d/ansifilter.fish
%{_datadir}/zsh/site-functions/_ansifilter

%if %{with gui}
%files gui
%doc ChangeLog.adoc README.adoc
%license COPYING
%{_bindir}/ansifilter-gui
%{_datadir}/applications/io.gitlab.saalen.ansifilter.desktop
%{_datadir}/pixmaps/ansifilter.*
%endif

%changelog
%autochangelog
