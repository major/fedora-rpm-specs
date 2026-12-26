%bcond_without check
%global srcname photutils

Name:           python-%{srcname}
Version:        3.2.0
Release:        %autorelease
Summary:        Astropy affiliated package for image photometry tasks
License:        BSD-3-Clause
URL:            https://photutils.readthedocs.io/en/stable/
Source0:        %{pypi_source}
ExcludeArch:    %{ix86}
BuildRequires:  gcc
%if %{with check}
# The test extra needs asdf, which is not in Fedora
BuildRequires:  %{py3_dist bottleneck}
BuildRequires:  %{py3_dist matplotlib}
BuildRequires:  %{py3_dist pytest}
BuildRequires:  %{py3_dist pytest-astropy-header}
BuildRequires:  %{py3_dist pytest-doctestplus}
BuildRequires:  %{py3_dist pytest-filter-subpackage}
BuildRequires:  %{py3_dist pytest-remotedata}
BuildRequires:  %{py3_dist rasterio}
BuildRequires:  %{py3_dist shapely}
BuildRequires:  %{py3_dist tqdm}
%endif

%global _description %{expand:
Photutils contains functions for:
 * estimating the background and background rms in astronomical images
 * detecting sources in astronomical images
 * estimating morphological parameters of those sources (e.g., 
    centroid and shape parameters)
 * performing aperture and PSF photometry}

%description %_description

%package -n python3-%{srcname}
Summary: %{summary}

Recommends: %{py3_dist matplotlib} >= 3.10

%description -n python3-%{srcname} %_description

%prep
%autosetup -n %{srcname}-%{version}
# Options of pytest-asdf-plugin, not in Fedora
sed -i '/^asdf_schema_/d' pyproject.toml

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files photutils

%if %{with check}
%check
%pyproject_verify_license
# Test the installed package, the source tree lacks the compiled extensions
conf=$PWD/pyproject.toml
pushd %{buildroot}%{python3_sitearch}
%pytest -c $conf --rootdir . -p no:cacheprovider \
    --ignore=photutils/asdf --ignore=photutils/converters --ignore=photutils/extension.py \
    photutils
popd
%endif

%files -n python3-%{srcname} -f %{pyproject_files}
%doc README.rst

%changelog
%autochangelog
