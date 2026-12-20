%global debug_package %{nil}
%bcond_without tests

Name:           python-py_build_cmake
Version:        0.5.1
Release:        %autorelease
Summary:        A modern PEP 517 compliant build backend that uses CMake
# Module license: MIT
# src/py_build_cmake/export/sdist.py and src/py_build_cmake/config/dynamic.py
# are BSD-3-Clause licensed
License:        MIT AND BSD-3-Clause
URL:            https://tttapa.github.io/py-build-cmake/
Source0:        https://github.com/tttapa/py-build-cmake/archive/refs/tags/%{version}/py-build-cmake-%{version}.tar.gz
BuildArch:      noarch
BuildRequires:  python3-devel
BuildRequires:  python3-pytest
BuildSystem:    pyproject
BuildOption(install):  --assert-license py_build_cmake
BuildOption(generate_buildrequires): -p

%global _description %{expand:
A modern PEP 517 compliant build backend for creating
Python packages with extensions built using CMake.
Features:
 - Building and packaging C, C++ or Fortran extension modules for Python using
   CMake
 - Declarative configuration using `pyproject.toml` ([PEP 621]
 - Editable/development installations for Python modules ([PEP 660]
 - Easy integration with pybind11, nanobind and SWIG, with stable ABI support
 - Stub generation for type checking and autocompletion
 - Customizable CMake configuration, build, and installation options
 - Support for installation of multiple configurations and components, across
   different Wheel packages
 - First-class cross-compilation support
 - Reproducible Wheels and source distributions
 - No dependency on setuptools
 - Compatible with cibuildwheel for building Wheels
...}
%description %_description

%package     -n python3-py_build_cmake
Summary:        A modern PEP 517 compliant build backend that uses CMake
%py_provides    python3-py-build-cmake
%description -n python3-py_build_cmake %_description

%prep -a
# Overrided by `BuildSystem`
#autosetup
#generate_buildrequires
#build
#install

# Set lower required version of pyproject-metadata module
%pyproject_patch_dependency pyproject-metadata:set_lower:0.9.1

%check -a
%if %{with tests}
%pytest
%endif

%files -n python3-py_build_cmake -f %{pyproject_files}
%doc README.md
%{_bindir}/py-build-cmake

%changelog
%autochangelog
