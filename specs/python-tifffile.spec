%global srcname tifffile

Name: python-%{srcname}
Version: 2026.12.12
Release: %autorelease
Summary: Read and write TIFF(r) files

License: BSD-3-Clause
URL: https://www.lfd.uci.edu/~gohlke/
Source0: %{pypi_source}

BuildArch: noarch

BuildRequires: python3-devel

%global _description %{expand:
Tifffile is a Python library to:
 * store numpy arrays in TIFF (Tagged Image File Format) files, and
 * read image and metadata from TIFF-like files used in bioimaging.}

%description %_description

%package -n python3-%{srcname}
Summary:        %{summary}
BuildRequires:  %{py3_dist setuptools}
# Testing
BuildRequires:  %{py3_dist pytest}
BuildRequires:  %{py3_dist fsspec}
BuildRequires:  %{py3_dist lxml}

%description -n python3-%{srcname} %_description

%prep
%autosetup -n %{srcname}-%{version}
# Remove shebangs, these modules are run through their entry points
sed -i '1{/^#!/d}' tifffile/{__main__,lsm2bin,tiff2fsspec,tiffcomment}.py

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install

%pyproject_save_files tifffile

%check
%pyproject_check_import -t
# Skip the tests that write files of several GB
export SKIP_LARGE=1
# These tests assume a little-endian host. The package is noarch, so check the
# builder instead of using ifarch
deselect=()
if [ "$(uname -m)" = s390x ]; then
  deselect=(
    --deselect='tests/test_tifffile.py::test_func_delta_codec[<-f4]'
    --deselect='tests/test_tifffile.py::test_func_delta_codec[<-f8]'
    --deselect='tests/test_tifffile.py::test_issue_planarconfig_invalid'
    --deselect='tests/test_tifffile.py::test_issue_predictor_uncompressed'
  )
fi
%pytest "${deselect[@]}" tests

%files -n python3-%{srcname} -f %{pyproject_files}
%doc README.rst
%{_bindir}/lsm2bin
%{_bindir}/tifffile
%{_bindir}/tiff2fsspec
%{_bindir}/tiffcomment

%changelog
%autochangelog
