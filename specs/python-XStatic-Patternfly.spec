%global pypi_name XStatic-Patternfly

Name:           python-%{pypi_name}
Version:        3.21.0.1
Release:        38%{?dist}
Summary:        Patternfly CSS/JS framework (XStatic packaging standard)

License:        Apache-2.0
URL:            https://www.patternfly.org/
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
Requires:       xstatic-patternfly-common

%{?python_provide:%python_provide python3-%{pypi_name}}

%description -n python3-%{pypi_name} %_description

This package provides Python 3 build of %{pypi_name}.

%package -n xstatic-patternfly-common
Summary:        %{summary}
Requires:       web-assets-filesystem

%description -n xstatic-patternfly-common %_description

This package contains the javascript files.

%prep -a
# patch to use webassets dir
sed -i "s|^BASE_DIR = .*|BASE_DIR = '%{_jsdir}/patternfly'|" xstatic/pkg/patternfly/__init__.py

%install -a
mkdir -p %{buildroot}%{_jsdir}/patternfly
mv %{buildroot}%{python3_sitelib}/xstatic/pkg/patternfly/data/* %{buildroot}%{_jsdir}/patternfly
rmdir %{buildroot}%{python3_sitelib}/xstatic/pkg/patternfly/data/
# fix execute flags for js
chmod 644 %{buildroot}%{_jsdir}/patternfly/js/*.js

%files -n python3-%{pypi_name}
%doc README.rst
%{python3_sitelib}/xstatic/pkg/patternfly
%{python3_sitelib}/XStatic_Patternfly-%{version}-py%{python3_version}-nspkg.pth
%{python3_sitelib}/xstatic_patternfly-%{version}.dist-info

%files -n xstatic-patternfly-common
%doc README.rst
%{_jsdir}/patternfly

%changelog
%autochangelog
