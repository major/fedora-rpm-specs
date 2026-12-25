%bcond_without check

%global srcname h5netcdf

Name: python-%{srcname}
Version: 1.9.0
Release: %autorelease
Summary: Python interface for the netCDF4 file-format in HDF5 files
License: BSD-3-Clause

URL: https://h5netcdf.org/
Source: %{pypi_source %{srcname}}

BuildArch: noarch
BuildRequires:  python3-devel

%global _description %{expand:
A Python interface for the netCDF4 file-format that reads and writes 
local or remote HDF5 files directly via h5py or h5pyd, without relying 
on the Unidata netCDF library.}     

%description %_description

%package -n python3-%{srcname}
Summary: %{summary}
# Optional upstream since 1.8.0, but it is the default backend and the only
# one in Fedora
Requires: %{py3_dist h5py}

%description -n python3-%{srcname}
%_description

%prep
%autosetup -n %{srcname}-%{version} -p1
# h5pyd, hsds and pyfive are not in Fedora, their tests are skipped if missing
sed -i -E '/^test = /s/"(h5pyd|hsds|pyfive)[^"]*", //g' pyproject.toml

%generate_buildrequires
%pyproject_buildrequires %{?with_check:-x test}

%build
%pyproject_wheel

%install
%pyproject_install

%pyproject_save_files -l h5netcdf

%check
%if %{with check}
%pytest
%else
%pyproject_check_import -e '*.test*'
%endif

%files -n python3-%{srcname} -f %{pyproject_files}
%doc README.rst AUTHORS.txt

%changelog
%autochangelog
