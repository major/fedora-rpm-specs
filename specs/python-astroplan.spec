%bcond_without check

%global srcname astroplan

Name:           python-%{srcname}
Version:        1.0
Release:        %autorelease
Summary:        Python package to help astronomers plan observations

License:        BSD-3-Clause
URL:            https://pypi.org/project/astroplan/
Source0:        %{pypi_source}

BuildArch:   noarch
ExcludeArch: %{ix86}


%global _description %{expand:
astroplan is an observation planning package for 
astronomers that can help you plan for everything but the clouds.

It is an in-development Astropy affiliated package that seeks to make your 
life as an observational astronomer a little less infuriating.}

%description %_description

%package -n python3-%{srcname}
Summary:        %{summary}
BuildRequires:  python3-devel
# Time zone data, instead of tzdata from PyPI
BuildRequires:  tzdata
Requires:       tzdata

%description -n python3-%{srcname} %_description

%prep
%autosetup -n %{srcname}-%{version} -p1
# Use the system time zone data
sed -i '/"tzdata>=/d' pyproject.toml
# Do not install docs and licenses as top level modules
sed -i '/^\[tool.setuptools.packages.find\]/a include = ["astroplan*"]' pyproject.toml
# pytest-mpl is only needed at this version to compare images
sed -i 's/"pytest-mpl>=.*"/"pytest-mpl"/' pyproject.toml

%generate_buildrequires
%pyproject_buildrequires -x all,test

%build
%pyproject_wheel

%install
%pyproject_install

%pyproject_save_files -l astroplan

%check
%pyproject_verify_license
%pyproject_check_import
%if %{with check}
# Tests that require network are marked as remote_data and skipped
%pytest
%endif

%files -n python3-%{srcname} -f %{pyproject_files}
%doc README.rst

%changelog
%autochangelog
