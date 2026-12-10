# Created by pyp2rpm-3.3.2

%global srcname flask-caching

Name:           python-%{srcname}
Version:        2.5.1
Release:        %autorelease
Summary:        Adds caching support to your Flask application

License:        BSD-3-Clause
URL:            https://github.com/sh4nks/flask-caching
Source0:        https://github.com/sh4nks/%{srcname}/archive/v%{version}/%{srcname}-v%{version}.tar.gz
# https://github.com/pallets-eco/flask-caching/pull/685
# this returns back code requires by redis-py 5.x but that is deprecated in redis-py >= 5.3.0
# once redis-py is rebased https://bugzilla.redhat.com/show_bug.cgi?id=2363123
# this patch can be removed
Patch0:         fix-redis-get-connection.patch

BuildArch:      noarch

BuildRequires:  python3-devel
BuildRequires:  python3dist(asgiref)
BuildRequires:  python3dist(cachelib)
BuildRequires:  python3dist(flask)
BuildRequires:  python3dist(pylibmc)
BuildRequires:  python3dist(pytest)
BuildRequires:  python3dist(pytest-cov)
BuildRequires:  python3dist(pytest-xprocess)
BuildRequires:  python3dist(pytest-asyncio)
BuildRequires:  python3dist(redis)
BuildRequires:  redis
BuildRequires:  python3dist(pallets-sphinx-themes)
BuildRequires:  python3dist(sphinx)
BuildRequires:  python3dist(sphinx-issues)
BuildRequires:  python3dist(sphinx-tabs)
BuildRequires:  python3dist(sphinxcontrib-log-cabinet)

%description
Flask-Caching Adds easy cache support to Flask

%package -n     python3-%{srcname}
Summary:        %{summary}

Requires:       python3dist(flask)
%description -n python3-%{srcname}
Flask-Caching Adds easy cache support to Flask

%package -n python-%{srcname}-doc
Summary:        Flask-Caching documentation
%description -n python-%{srcname}-doc
Documentation for Flask-Caching

%prep
%autosetup -n %{srcname}-%{version} -p1
sed -i 's/release, version = get_version("Flask-Caching")/release, version = ("%{version}", "%{version}")/' docs/conf.py

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel
# generate html docs
PYTHONPATH=${PWD} sphinx-build-3 docs html
# remove the sphinx-build leftovers
rm -rf html/.{doctrees,buildinfo}

%install
%pyproject_install
%pyproject_save_files flask_caching

%check
%pyproject_verify_license
%pytest --deselect tests/test_backend_cache.py::TestRedisCache::test_generic_inc_dec --deselect tests/test_memoize.py::test_memoize_hashes

%files -n python3-%{srcname} -f %{pyproject_files}
%doc README.md

%files -n python-%{srcname}-doc
%doc html
%license LICENSE docs/license.rst

%changelog
%autochangelog
