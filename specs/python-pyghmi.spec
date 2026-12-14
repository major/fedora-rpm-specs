%global sname pyghmi

%global _description %{expand:
This is a pure Python implementation of IPMI protocol.

The included pyghmicons and pyghmiutil scripts demonstrate how one may
incorporate the pyghmi library into a Python application.}


Summary: Python General Hardware Management Initiative (IPMI and others)
Name: python-%{sname}
Version: 1.6.20
Release: %autorelease
Source0: https://tarballs.opendev.org/x/%{sname}/%{sname}-%{version}.tar.gz
License: Apache-2.0
BuildArch: noarch
Url: https://opendev.org/x/pyghmi

BuildRequires: python3-devel


%description %{_description}


%package -n python3-%{sname}
Summary: %{summary}


%description -n python3-%{sname} %{_description}


%package -n python3-%{sname}-tests
Summary: %{summary}
Requires: python3-%{sname} = %{version}-%{release}


%description -n python3-%{sname}-tests
%_description

Tests for the pyghmi library


%package -n python-%{sname}-doc
Summary: The pyghmi library documentation


%description -n python-%{sname}-doc
Documentation for the pyghmi library


%prep
%autosetup -n %{sname}-%{version}

sed -i '/^coverage[^a-zA-Z]/d' test-requirements.txt

# Drop global openstack constraints
sed -i /^[[:space:]]*-c{env:.*_CONSTRAINTS_FILE.*/d tox.ini

%generate_buildrequires
%pyproject_buildrequires -t -e docs,%{default_toxenv}


%build
%pyproject_wheel

%tox -e docs

# remove the sphinx-build leftovers
rm -rf doc/build/html/.{doctrees,buildinfo}


%install
%pyproject_install

%pyproject_save_files -l pyghmi


%check
%tox -e %{default_toxenv}


%files -n python3-%{sname} -f %{pyproject_files}
%license LICENSE
%{_bindir}/pyghmicons
%{_bindir}/pyghmiutil
%{_bindir}/virshbmc
%{_bindir}/fakebmc
%exclude %{python3_sitelib}/%{sname}/tests


%files -n python3-%{sname}-tests
%license LICENSE
%{python3_sitelib}/%{sname}/tests


%files -n python-%{sname}-doc
%license LICENSE
%doc doc/build/html README.md


%changelog
%autochangelog
