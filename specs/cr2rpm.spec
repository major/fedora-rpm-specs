Name:           cr2rpm
Version:        0.5.0
Release:        %autorelease
Summary:        Generate RPM spec files from Crystal shard manifests

License:        GPL-3.0-or-later
URL:            https://forge.fedoraproject.org/crystal/cr2rpm
Source0:        %{url}/archive/v%{version}.tar.gz#/%{name}-%{version}.tar.gz

BuildArch:      noarch

BuildRequires:  crystal-rpm-macros
BuildRequires:  git-core
BuildRequires:  pyproject-rpm-macros
BuildRequires:  python3-devel
BuildRequires:  python3dist(pytest)

Recommends:     crystal-rpm-macros
Recommends:     git-core
Recommends:     rpm-build
Recommends:     rpmlint

%description
cr2rpm is a command-line tool designed for Fedora packagers to inspect Crystal
shards, generate standard-compliant Fedora RPM spec files from shard manifests
and lock files, package reproducible vendor archives with bundled provides,
format topological Mock chain build sequences, and run mechanical package
reviews against specs and SRPM archives.


%prep
%autosetup -n %{name}


%generate_buildrequires
%pyproject_buildrequires


%build
%pyproject_wheel


%install
%pyproject_install
%pyproject_save_files -l cr2rpm


%check
%pytest


%files -f %{pyproject_files}
%doc CHANGELOG.rst README.rst
%{_bindir}/cr2rpm


%changelog
%autochangelog
