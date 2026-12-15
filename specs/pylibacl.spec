Name:           pylibacl
Summary:        POSIX.1e ACLs library wrapper for Python
Version:        0.8.0
Release:        %autorelease
License:        LGPL-2.1-or-later
URL:            https://pylibacl.k1024.org
Source0:        %{url}/downloads/%{name}-%{version}.tar.gz
Source1:        %{url}/downloads/%{name}-%{version}.tar.gz.asc
Source2:        https://k1024.org/files/key.asc

BuildRequires:  gcc
BuildRequires:  libacl-devel
BuildRequires:  python3-devel
BuildRequires:  openpgpverify
BuildRequires:  python3dist(pytest)

%global _description %{expand:
Python extension module for POSIX ACLs. It allows to query, list,
add and remove ACLs from files and directories.}

%description %_description

%package -n python3-%{name}
Summary: %{summary}

Provides:  py3libacl = %{version}-%{release}
Obsoletes: py3libacl < 0.5.4

%description -n python3-%{name} %_description

%prep
%{openpgpverify} --keyring='%{SOURCE2}' --signature='%{SOURCE1}' --data='%{SOURCE0}'
%autosetup -p1

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files -l 'posix1e*'

%check
%pyproject_check_import

# the module is just a C extension => need to add the installed destination to
# PYTHONPATH, otherwise it won't be found
export PYTHONPATH=%{buildroot}%{python3_sitearch}:$PYTHONPATH
# One test crashes on s390x: https://github.com/iustin/pylibacl/issues/20
python3 -m pytest tests -v \
%ifarch s390x
  -k 'not TestAclExtensions'
%endif

%files -n python3-%{name} -f %{pyproject_files}
%doc README.md NEWS.md


%changelog
%autochangelog
