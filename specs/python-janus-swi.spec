# The 1.5.3 release has not been tagged on github
%global commit  05ec6a237e8f27326c28f7ea4b67a31b89bfee21
%global shortcommit %{sub %{commit} 1 7}
%global gitdate 20261124
%global giturl  https://github.com/SWI-Prolog/packages-swipy

Name:           python-janus-swi
Version:        1.5.3
Release:        %autorelease
Summary:        Bidirectional interface between SWI Prolog and Python

License:        BSD-2-Clause
URL:            https://www.swi-prolog.org/
VCS:            git:%{giturl}.git
Source:         %{giturl}/archive/%{commit}/janus-%{shortcommit}.tar.gz

# See https://fedoraproject.org/wiki/Changes/EncourageI686LeafRemoval
ExcludeArch:    %{ix86}
BuildSystem:    pyproject
BuildOption(install): -l janus_swi

BuildRequires:  gcc
BuildRequires:  %{py3_dist pytest}
BuildRequires:  swi-prolog-core-packages

%global common_desc %{expand:This package implements a ready-to-use bidirectional interface between SWI
Prolog and Python.}

%description
%common_desc

%package -n python3-janus-swi
Summary:        Bidirectional interface between SWI Prolog and Python
Requires:       swi-prolog-core-packages

%description -n python3-janus-swi
%common_desc

%prep
%autosetup -n packages-swipy-%{commit}

%conf
# Avoid unwanted rpaths
sed -i 's|-rpath={props\["PLLIBDIR"\]},||' setup.py

%build -p
# Do not pass -pthread to the compiler or linker
export LDSHARED="gcc -shared"

%check
%pytest -v

%files -n python3-janus-swi -f %{pyproject_files}
%doc README.md
%exclude %{python3_sitearch}/janus_swi/*.c

%changelog
%autochangelog
