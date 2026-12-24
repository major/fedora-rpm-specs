# Where the src comes from
%global forgeurl https://github.com/numba/numba
# check everything takes a long time
%bcond_with check

Name:           python-numba
Version:        0.68.1
Release:        %{autorelease}
Summary:        NumPy aware dynamic Python compiler using LLVM
License:        BSD-2-Clause AND BSD-3-Clause AND 0BSD AND MIT AND MIT-CMU AND PSF-2.0 AND LicenseRef-Fedora-Public-Domain
# The main license is BSD-2-Clause
# Some others
#
# BSD-3-Clause
# numba/_hashtable.cpp
# numba/cloudpickle/cloudpickle.py
#
# MIT
# LICENSES.third-party
# license checker marks this as MIT, it is actually complicated
#   addirs - MIT : numba/misc/appdirs.py
#   NetworkX - BSD 3 : a pull request based on NetworkX code
#   graphviz - MIT
#   cpython - PSF-2.0
#   unicode - MIT-CMU
#     numba/_helperlib.c
#     numba/cpython/hashing.py
#     numba/cpython/unicode.py
#   cuda half - removed
#   numba-cuda - removed 
#
# BSD 0
# numba/pythoncapi_compat.h
#
# public domain - LicenseRef-Fedora-Public-Domain
# version.py
URL:            https://numba.pydata.org/

# https://github.com/numba/numba/issues/9881
# Remove cuda and repackage with the fetch.sh script
Source0:         %{version}.tar.gz
Source1:         fetch.sh

# Remove cuda patches
# The upstream has been unresponsive for issue 9881.
# These are fedora only patches.
Patch1:         0001-Skip-CUDA-sysinfo-when-numba.cuda-is-not-shipped.patch
Patch2:         0002-Test-suite-support-for-builds-without-numba.cuda.patch

BuildRequires:  gcc-c++
BuildRequires:  python3-devel
BuildRequires:  tbb-devel

%global _description %{expand:
Numba is an open source, NumPy-aware optimizing compiler for Python
sponsored by Anaconda, Inc. It uses the LLVM compiler project to generate
machine code from Python syntax. }

%description %_description

%package -n     python3-numba
Summary:        %{summary}

# Some bundled bits
# numba/cloudpickle
Provides: bundled(python3dist(cloudpickle)) = 3.1.1
# numba/misc/appdirs.py
Provides: bundled(python3dist(appdirs)) = 1.4.1
# numba/pythoncapi_compat.h
Provides: bundled(pythoncapi_compat)

%description -n python3-numba %_description

%prep
%autosetup -p1 -n numba-%{version}

# rm what we do not use
rm -rf .github buildscripts docs maint
# should have been removed by the fetch.sh script
if [ -d numba/cuda ]; then
    false
fi
sed -i -e 's@ext_cuda_extras, ext_devicearray@ ext_devicearray@' setup.py
# no python gdb
rm -rf numba/tests/gdb numba/tests/test_gdb_bindings.py numba/tests/test_gdb_dwarf.py

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%check
%pyproject_check_import -e 'numba.tests.pycc_distutils_usecase.setup_distutils' -e 'numba.tests.pycc_distutils_usecase.setup_distutils_nested' -e 'numba.tests.pycc_distutils_usecase.setup_setuptools' -e 'numba.tests.pycc_distutils_usecase.setup_setuptools_nested' -e 'numba.misc.dump_style' -e 'numba.misc.gdb_print_extension' -e 'numba.testing.notebook' 

export PYTHONWARNINGS=ignore
export PATH=%{buildroot}%{_bindir}:$PATH
export PYTHONPATH="%{buildroot}%{python3_sitearch}"
export PYTHONDONTWRITEBYTECODE=1
# resolve this error
# ImportError: Numba could not be imported.
# Please see the development set up guide:
# https://numba.readthedocs.io/en/stable/developer/contributing.html.
# https://numba.readthedocs.io/en/stable/user/faq.html#numba-could-not-be-imported
cd %{_builddir}
python3 -sP -m numba.runtests -v -b numba.tests.test_usecases

%if %{with check}
python3 -sP -m numba.runtests -v -b -m %{_smp_build_ncpus} numba.tests
%endif

# remove test run from install
# Installed (but unpackaged) file(s) found:
# /usr/lib64/python3.15/site-packages/numba/tests/__pycache__/cfunc_cache_usecases.add_usecase-21.py315.1.nbc
# /usr/lib64/python3.15/site-packages/numba/tests/__pycache__/cfunc_cache_usecases.add_usecase-21.py315.nbi
rm -rf %{buildroot}%{python3_sitearch}/numba/tests/__pycache__/*.{nbc,nbi}

%install
%pyproject_install
%pyproject_save_files -l numba

# python3-numba.x86_64: E: non-executable-script .../numba/misc/appdirs.py
# remove the shebang line, only if there is one.
sed -i -e '1{/^#!/d}' %{buildroot}%{python3_sitearch}/numba/misc/appdirs.py

%files -n python3-numba  -f %{pyproject_files}
%license LICENSE LICENSES.third-party
%doc README.rst
%{_bindir}/numba

%changelog
%autochangelog
