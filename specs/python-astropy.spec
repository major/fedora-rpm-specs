%bcond_without check

%global srcname astropy
%global srcversion 8.0.3

Name: python-%{srcname}
Version: %{srcversion}
Release: %autorelease
Summary: A Community Python Library for Astronomy
# File _strptime.py is under Python-2.0.1
# jquery is MIT
License: BSD-3-Clause AND CFITSIO AND Python-2.0.1 AND MIT

URL: http://astropy.org
Source: %{pypi_source %{srcname} %{srcversion}}
Source: astropy-README.dist
# Please, do not change the compilation flags
Patch: restore-compilation-flags.patch
Patch: python-astropy-system-configobj.patch
Patch: fix-doctest.patch
# Bounds checks in the bundled cfitsio decompressors, CVE-2026-111125
Patch: cfitsio-4.8.0-bounds-checks.patch
# Validate compressed tiles, CVE-2026-111124. Merged upstream after 8.0.3
# https://github.com/astropy/astropy/pull/20930
Patch: astropy-pr20930-validate-compressed-tiles.patch
# Heap buffer overflow in the bundled wcslib, fixed in astropy 8.1.0
# https://github.com/astropy/astropy/issues/20349
Patch: wcslib-8.10-wcsprintf-overflow.patch
# Handle FMA precision differences on ppc64le
Patch: ppc64le-fix-test_polynomial_poorly_conditioned.patch

BuildRequires: gcc
BuildRequires: expat-devel
# Not unbundled
#BuildRequires: wcslib-devel >= 8.6
BuildRequires: python3-devel

# https://fedoraproject.org/wiki/Changes/EncourageI686LeafRemoval
ExcludeArch: %{ix86}

%global _description %{expand:
The Astropy project is a common effort to develop a single core package
for Astronomy. Major packages such as PyFITS, PyWCS, vo, and asciitable
already merged in, and many more components being worked on. In
particular, we are developing imaging, photometric, and spectroscopic
functionality, as well as frameworks for cosmology, unit handling, and
coordinate transformations.}

%description %_description

%package -n python3-%{srcname}
Summary: %{summary}
BuildRequires: %{py3_dist tox}
BuildRequires: %{py3_dist pytest}
BuildRequires: %{py3_dist hypothesis}
BuildRequires: %{py3_dist scipy}
BuildRequires: %{py3_dist matplotlib}
BuildRequires: %{py3_dist h5py}
BuildRequires: %{py3_dist scikit-image}
# Unbundled
BuildRequires: %{py3_dist configobj}
Requires: %{py3_dist configobj}
# Bundled
Provides: bundled(cfitsio) = 4.7.0
Provides: bundled(jquery) = 3.60
Provides: bundled(wcslib) = 8.6
Provides: bundled(python-ply) = 3.11

%description -n python3-%{srcname}
%_description

%package -n %{srcname}-tools
Summary: Astropy utility tools
BuildArch: noarch
Requires: python3-%{srcname} = %{version}-%{release} 

%description -n %{srcname}-tools
Utilities provided by Astropy.

%prep
%autosetup -n %{srcname}-%{srcversion} -p1
rm -rf astropy/extern/configobj
rm -rf cextern/expat
# The buils system requires a subset of the header files
# cel.h, lin.h, prj.h, spc.h, spx.h, tab.h, wcs.h, 
# wcserr.h, wcsmath.h, wcsprintf.h
#rm -rf cextern/wcslib/C/*.c

# Plugins not in Fedora. Register the markers of pytest-skip-slow here and
# deselect them in check, as the plugin does by default
sed -i -E -e '/"pytest-(run-parallel|skip-slow)[>=]/d' \
 -e 's/^( *)"mpl_image_compare",$/&\n\1"slow: slow test",\n\1"hugemem: memory intensive test",/' pyproject.toml
grep -q '"hugemem: memory intensive test"' pyproject.toml

# Apparently, --current-env doesn't like {list_dependencies_command}
sed -i 's/{list_dependencies_command}/python -m pip freeze --all/g' tox.ini

export ASTROPY_USE_SYSTEM_ERFA=1
export ASTROPY_USE_SYSTEM_EXPAT=1
#export ASTROPY_USE_SYSTEM_WCSLIB=1
%generate_buildrequires
%if %{with check}
%pyproject_buildrequires -e %{toxenv}-test
%else
%pyproject_buildrequires 
%endif

%build
export ASTROPY_USE_SYSTEM_ERFA=1
export ASTROPY_USE_SYSTEM_EXPAT=1
#export ASTROPY_USE_SYSTEM_WCSLIB=1
# Search for headers in subdirs
#export CPATH="/usr/include/wcslib"
%pyproject_wheel

%install
export ASTROPY_USE_SYSTEM_ERFA=1
export ASTROPY_USE_SYSTEM_EXPAT=1
#export ASTROPY_USE_SYSTEM_WCSLIB=1
# Search for headers in subdirs
#export CPATH="/usr/include/wcslib"
%pyproject_install

%pyproject_save_files -l astropy

%check
%if %{with check}
pytest_args=(
 -k "not (test_coverage or test_basic_testing_completeness or test_all_included)"
 -m "not slow and not hugemem"
 --verbosity=0
# Some doctest are failing because of different output in big/little endian
%ifarch s390x
 --ignore ../../docs/io/fits/appendix/faq.rst
 --ignore ../../docs/io/fits/index.rst
 --ignore ../../docs/io/fits/usage/image.rst
 --ignore ../../docs/io/fits/usage/unfamiliar.rst
%endif
)

%tox -- --parallel 0 -- "${pytest_args[@]}"

%else
%pyproject_check_import -t
%endif


%files -n %{srcname}-tools
%{_bindir}/*

%files -n python3-%{srcname} -f %{pyproject_files}
%doc README.rst 

%changelog
%autochangelog
