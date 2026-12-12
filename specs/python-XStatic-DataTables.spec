%global pypi_name XStatic-DataTables

Name:           python-%{pypi_name}
Version:        1.10.15.1
Release:        38%{?dist}
Summary:        DataTables jquery javascript framework (XStatic packaging standard)

License:        Apache-2.0
URL:            https://datatables.net/
Source0:        https://pypi.io/packages/source/X/%{pypi_name}/%{pypi_name}-%{version}.tar.gz
BuildArch:      noarch
BuildSystem:    pyproject
BuildOption(install):  xstatic
BuildRequires:  python3-pkg-resources
BuildRequires:  web-assets-devel

%global _description %{expand:
JavaScript library packaged for setuptools (easy_install) / pip.

This package is intended to be used by any project that needs these files.

It intentionally does not provide any extra code except some metadata
nor has any extra requirements.
}

%description %_description

%package -n python3-%{pypi_name}
Summary:        %{summary}

Requires:       python3-XStatic
Requires:       xstatic-datatables-common

%description -n python3-%{pypi_name} %_description

This package provides Python 3 build of %{pypi_name}.

%package -n xstatic-datatables-common
Summary:        %{summary}

Requires:       web-assets-filesystem

%description -n xstatic-datatables-common %_description

This package contains the javascript files.

%prep -a
# patch to use webassets dir
sed -i "s|^BASE_DIR = .*|BASE_DIR = '%{_jsdir}/datatables'|" xstatic/pkg/datatables/__init__.py

%install -a
mkdir -p %{buildroot}%{_jsdir}/datatables
mv %{buildroot}%{python3_sitelib}/xstatic/pkg/datatables/data/* %{buildroot}%{_jsdir}/datatables
rmdir %{buildroot}%{python3_sitelib}/xstatic/pkg/datatables/data/
# fix execute flags for js
chmod 644 %{buildroot}%{_jsdir}/datatables/js/*.js

%files -n python3-%{pypi_name}
%doc README.txt
%{python3_sitelib}/xstatic/pkg/datatables
%{python3_sitelib}/XStatic_DataTables-%{version}-py%{python3_version}-nspkg.pth
%{python3_sitelib}/xstatic_datatables-%{version}.dist-info/
#/usr/lib/python3.15/site-packages/xstatic_datatables-1.10.15.1.dist-info/

%files -n xstatic-datatables-common
%doc README.txt
%{_jsdir}/datatables

%changelog
%autochangelog
