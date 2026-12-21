%global sources_gpg 1

# Disable docs until bs4 package is available
%global with_doc 0

%global pypi_name openstacksdk

%global common_desc %{expand:
A collection of libraries for building applications to work with OpenStack
clouds.}


Name:           python-%{pypi_name}
Version:        4.27.0
Release:        %autorelease
Summary:        An SDK for building applications to work with OpenStack

License:        Apache-2.0
URL:            http://www.openstack.org/
Source0:        http://tarballs.openstack.org/%{pypi_name}/%{pypi_name}-%{version}.tar.gz
# Required for tarball sources verification
%if 0%{?sources_gpg} == 1
Source101:      http://tarballs.openstack.org/%{pypi_name}/%{pypi_name}-%{version}.tar.gz.asc
%endif


BuildArch:      noarch

BuildRequires:  git-core
BuildRequires:  python3-devel

%if 0%{?sources_gpg} == 1
BuildRequires: openpgpverify
BuildRequires: openstack-release-keyring
%endif


%description
%{common_desc}


%package -n python3-%{pypi_name}
Summary:        An SDK for building applications to work with OpenStack
Provides:       python3-%{pypi_name}-tests = %{version}-%{release}
Obsoletes:      python3-%{pypi_name}-tests < 4.21.0-1


%description -n python3-%{pypi_name}
%{common_desc}


%if 0%{?with_doc}
%package -n python-%{pypi_name}-doc
Summary:        An SDK for building applications to work with OpenStack - documentation
%description -n python-%{pypi_name}-doc
A collection of libraries for building applications to work with OpenStack
clouds - documentation.
%endif


%prep
%if 0%{?sources_gpg} == 1
%{openpgpverify}  --keyring=%{openstack_release_keyring} --signature=%{SOURCE101} --data=%{SOURCE0}
%endif

%autosetup -n %{pypi_name}-%{version} -S git -p 1

# This unit test requires python-prometheus, which is optional and not needed
rm -f openstack/tests/unit/test_stats.py

sed -i /^[[:space:]]*-c{env:.*_CONSTRAINTS_FILE.*/d tox.ini

%pyproject_patch_dependency coverage:ignore
%pyproject_patch_dependency hacking:ignore
%pyproject_patch_dependency statsd:ignore
%pyproject_patch_dependency reno:ignore


%generate_buildrequires
%if 0%{?with_doc}
%pyproject_buildrequires -t -e %{default_toxenv},docs
%else
%pyproject_buildrequires -t -e %{default_toxenv}
%endif


%build
%pyproject_wheel


%if 0%{?with_doc}
# generate html docs
%tox -e docs
# remove the sphinx-build-3 leftovers
rm -rf doc/build/html/.{doctrees,buildinfo}
%endif


%install
%pyproject_install

%pyproject_save_files -l openstack


%check
%pyproject_verify_license
rm -f ./openstack/tests/unit/test_hacking.py
%tox -e %{default_toxenv} -- -- --exclude-regex '(openstack.tests.unit.test_connection.TestConnection.test_create_unknown_proxy|openstack.tests.unit.test_missing_version.TestMissingVersion.test_unsupported_version_override)'


%files -n python3-%{pypi_name} -f %{pyproject_files}
%doc README.rst ChangeLog
%{_bindir}/openstack-inventory
%exclude %{python3_sitelib}/openstack/tests


%if 0%{?with_doc}
%files -n python-%{pypi_name}-doc
%doc doc/build/html
%license LICENSE
%endif


%changelog
%autochangelog
