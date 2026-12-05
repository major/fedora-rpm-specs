%bcond_without tests

%global _description %{expand:
PyPlane is a free software for phase plane analysis of second order dynamical
systems written in PYTHON and PyQT5. Comparable to MATLAB's pplane.}

%global forgeurl https://github.com/TUD-RST/pyplane
Name:           pyplane
Version:        2.0.2
Summary:        Phase plane analysis of nonlinear systems

%global  tag PyPlane_v%{version}
%forgemeta

Release:        %autorelease
License:        GPL-3.0-only
URL:            %{forgeurl}
Source0:        %{forgesource}

BuildArch:      noarch

BuildRequires:  python3-devel
BuildRequires:  libappstream-glib
BuildRequires:  desktop-file-utils
%if %{with tests}
BuildRequires:  %{py3_dist pytest}
# bits not mentioned in install_requires
BuildRequires:  texlive-latex
BuildRequires:  texlive-dvipng
%endif

# Optional but readme says they improve the graphs etc., so add them as weak
# dependencies
Recommends:     texlive-latex
Recommends:     texlive-dvipng

# Add virtual provides to help users find it
Provides:       python3-pyplane

%description %_description

%prep
%forgesetup

# fix the launchable desktop-id so it matches the installed .desktop file
sed -i 's|io.github.tud_rst.pyplane.desktop|pyplane.desktop|' \
    packaging/linux/pyplane.metainfo.xml
# drop the remote screenshot; the sealed build chroot has no network to
# validate the raw.githubusercontent.com URL
sed -i '/  <screenshots>/,/  <\/screenshots>/d' \
    packaging/linux/pyplane.metainfo.xml

# correct import in test script
sed -i -e '/sys.path.append/ d' -e 's/import core./import pyplane.core./' tests/test_core.py

%generate_buildrequires
# the install requirements seem to be required for tests, so include them
%pyproject_buildrequires %{?with_tests:-r}

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files pyplane

desktop-file-install --dir=%{buildroot}%{_datadir}/applications packaging/linux/pyplane.desktop
desktop-file-validate %{buildroot}%{_datadir}/applications/pyplane.desktop

install -Dm644 packaging/linux/pyplane.metainfo.xml \
    %{buildroot}%{_datadir}/metainfo/io.github.tud_rst.pyplane.metainfo.xml
appstream-util validate-relax \
    %{buildroot}%{_datadir}/metainfo/io.github.tud_rst.pyplane.metainfo.xml

install -Dm644 pyplane/resources/pyplane_logo.svg \
    %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/pyplane_logo.svg

%check
%if %{with tests}
%{pytest}
%endif

%files -f %{pyproject_files}
%{_datadir}/applications/pyplane.desktop
%{_datadir}/metainfo/io.github.tud_rst.pyplane.metainfo.xml
%{_datadir}/icons/hicolor/scalable/apps/pyplane_logo.svg
%doc README.md AUTHORS
%{_bindir}/pyplane

%changelog
%autochangelog
