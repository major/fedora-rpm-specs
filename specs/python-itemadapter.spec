%global pkg_name itemadapter
%global desc %{expand:
The ItemAdapter class is a wrapper for data container objects,
providing a common interface to handle objects of different
types in an uniform manner, regardless of their underlying implementation.}

# break the loop: scrapy pulls in itemloaders which requires itemadapter
%bcond bootstrap 0
%bcond scrapy %{without bootstrap}

Name:		python-itemadapter
Version:	0.14.0
Release:	%autorelease
Summary:	The ItemAdapter class is a wrapper for data container object

License:	BSD-3-Clause
URL:		https://github.com/scrapy/itemadapter
Source0:	%{pypi_source %pkg_name}

BuildArch:	noarch

%description
%{desc}

%package -n python3-%{pkg_name}
Summary:	%{summary}

BuildRequires:	pyproject-rpm-macros
BuildRequires:	python3-devel


%description -n python3-%{pkg_name}
%{desc}


%prep
%autosetup -p1 -n %{pkg_name}-%{version}

%generate_buildrequires
%pyproject_buildrequires -t -x attrs,pydantic%{?with_scrapy:,scrapy}

%build
%pyproject_wheel


%install
%pyproject_install
%pyproject_save_files -l itemadapter

%check
%pyproject_verify_license
%pyproject_check_import
%pytest

%files -n python3-%{pkg_name} -f %{pyproject_files}
%doc README.md

%changelog
%autochangelog
