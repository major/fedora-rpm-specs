# Run tests with uvloop? Retired due to RHBZ#2372190, then re-introduced.
%bcond uvloop %[ %{undefined fc44} && %{undefined fc45} ]

Name:           python-asyncpg
Summary:        A fast PostgreSQL Database Client Library for Python/asyncio
Version:        0.32.0
Release:        %autorelease

# The entire source is Apache-2.0, except:
#
# 0BSD:
# - asyncpg/protocol/record/pythoncapi_compat.h (unbundled in %%prep, but
#   header-only libraries are treated like static libraries, so this still
#   affects the License expression)
# PSF-2.0:
# - asyncpg/protocol/record/recordobj.c
# - asyncpg/_asyncio_compat.py
License:        Apache-2.0 AND 0BSD AND PSF-2.0
URL:            https://github.com/MagicStack/asyncpg
Source:         %{pypi_source asyncpg}

# Make the license metadata more complete
# https://github.com/MagicStack/asyncpg/pull/1405
Patch:          %{url}/pull/1405.patch

BuildSystem:    pyproject
BuildOption(install): --assert-license asyncpg
BuildOption(generate_buildrequires): --extras gssauth --dependency-groups test

BuildRequires:  gcc

# Unbundled header-only library. Dependency on -static per guidelines,
# https://docs.fedoraproject.org/en-US/packaging-guidelines/#_packaging_header_only_libraries.
BuildRequires:  pythoncapi-compat-static

# For krb5-config binary
BuildRequires:  krb5-devel
# For /usr/sbin/kdb5_util binary
BuildRequires:  krb5-server
# For kinit binary
BuildRequires:  krb5-workstation
# For pg_config binary
BuildRequires:  libpq-devel
# For pg_ctl binary
BuildRequires:  postgresql-server
# For citext extension
BuildRequires:  postgresql-contrib

# Note that asyncpg/pgproto comes from a git submodule referencing a separate
# project, https://github.com/MagicStack/py-pgproto. However, we do not treat
# it as a bundled dependency because it contains only sources; it has no build
# system and is not designed for separate installation; and it is managed as a
# part of the asyncpg package, as evidenced by the comment “This module is part
# of asyncpg” in the file headers.

%global common_description %{expand:
asyncpg is a database interface library designed specifically for PostgreSQL
and Python/asyncio. asyncpg is an efficient, clean implementation of PostgreSQL
server binary protocol for use with Python’s asyncio framework. You can read
more about asyncpg in an introductory blog post
http://magic.io/blog/asyncpg-1m-rows-from-postgres-to-python/.}

%description %{common_description}


%package -n python3-asyncpg
Summary:        %{summary}

Obsoletes:      %{name}-doc < 0.27.0-5

%description -n python3-asyncpg %{common_description}


%pyproject_extras_subpkg --name python3-asyncpg gssauth


%prep -a
# Remove pre-generated C sources from Cython to ensure they are re-generated
# and not used in the build. Note that recordobj.c is not a generated source,
# and must not be removed!
find asyncpg -type f -name '*.c' ! -name 'recordobj.c' -print -delete

# https://docs.fedoraproject.org/en-US/packaging-guidelines/Python/#_linters
%pyproject_patch_dependency flake8-pyi:ignore
%pyproject_patch_dependency flake8:ignore
%pyproject_patch_dependency mypy:ignore

# Do not upper-bound the Python interpreter version for the uvloop test
# dependency. First, a missing uvloop breaks the test if we do not adjust the
# uvloop bcond; second, we may have a working python3-uvloop packaged even if
# there is no corresponding binary wheel on PyPI. We use sed since "tomcli set
# ... lists replace ..." only supports a fixed replacement string.
sed --regexp-extended --in-place "s/('uvloop\\b.*);.*'/\\1'/" pyproject.toml
%if %{without uvloop}
%pyproject_patch_dependency uvloop:ignore
%endif

# Unbundle pythoncapi-compat.
ln --symbolic --verbose --force /usr/include/pythoncapi_compat.h \
    asyncpg/protocol/record/pythoncapi_compat.h


%generate_buildrequires -p
export ASYNCPG_BUILD_CYTHON_ALWAYS=1


%build -p
export ASYNCPG_BUILD_CYTHON_ALWAYS=1


%check -a
%pyproject_verify_license

%if v"0%{?python3_version}" >= v"3.16"
# Python 3.16.0a2: TestConnectParams.test_connect_params fails
# https://github.com/MagicStack/asyncpg/issues/1409
# https://bugzilla.redhat.com/show_bug.cgi?id=2576594
#
# Due to https://github.com/python/cpython/pull/159122 for
# https://github.com/python/cpython/issues/88037. Waiting for an upstream fix.
x="${x-} --deselect=tests/test_connect.py::TestConnectParams::test_connect_params"
%endif

# See the “test” target in the Makefile:
PYTHONASYNCIODEBUG=1 %pytest ${x-} -k "${k-}" -rs
%pytest ${x-} -k "${k-}" -rs
%if %{with uvloop}
USE_UVLOOP=1 %pytest ${x-} -k "${k-}" -rs
%endif


%files -n python3-asyncpg -f %{pyproject_files}
%doc README.rst


%changelog
%autochangelog
