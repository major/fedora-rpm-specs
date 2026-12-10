%global sources_gpg 1
%global sources_gpg_sign 0x7f0f63951535b4d12d3fa55dece58d3984d688d7

%global with_doc 1
%global pypi_name oslo.log
%global pkg_name oslo-log

%global common_desc %{expand:
OpenStack logging configuration library provides standardized configuration
for all openstack projects. It also provides custom formatters, handlers and
support for context specific logging (like resource id’s etc).}


Name:           python-oslo-log
Version:        8.4.0
Release:        %autorelease
Summary:        OpenStack Oslo Log library

License:        Apache-2.0
URL:            http://launchpad.net/oslo
Source0:        https://tarballs.openstack.org/%{pypi_name}/oslo_log-%{version}.tar.gz
%if 0%{?sources_gpg} == 1
Source101:        https://tarballs.openstack.org/%{pypi_name}/oslo_log-%{version}.tar.gz.asc
Source102:        https://releases.openstack.org/_static/%{sources_gpg_sign}.txt
%endif
BuildArch:      noarch

BuildRequires:  python3-devel
BuildRequires:  git-core

# Required for tarball sources verification
%if 0%{?sources_gpg} == 1
BuildRequires:  openpgpverify
%endif

%description
%{common_desc}


%pyproject_extras_subpkg -n python3-%{pkg_name} systemd fixtures


%package -n python3-%{pkg_name}
Summary:        OpenStack Oslo Log library
Requires:       python-%{pkg_name}-lang = %{version}-%{release}

%description -n python3-%{pkg_name}
%{common_desc}

%if 0%{?with_doc}
%package -n python-%{pkg_name}-doc
Summary:    Documentation for the Oslo Log handling library


%description -n python-%{pkg_name}-doc
Documentation for the Oslo Log handling library.
%endif


%package -n python3-%{pkg_name}-tests
Summary:    Tests for the Oslo Log handling library
Requires:   python3-%{pkg_name} = %{version}-%{release}


%description -n python3-%{pkg_name}-tests
%{common_desc}

Tests for the Oslo Log handling library.


%package  -n python-%{pkg_name}-lang
Summary:   Translation files for Oslo log library


%description -n python-%{pkg_name}-lang
Translation files for Oslo log library

%prep
%if 0%{?sources_gpg} == 1
%{openpgpverify}  --keyring=%{SOURCE102} --signature=%{SOURCE101} --data=%{SOURCE0}
%endif
%autosetup -n oslo_log-%{version} -S git

sed -i '1{/^#!/d}' oslo_log/cmds/convert_json.py

sed -i /^[[:space:]]*-c{env:.*_CONSTRAINTS_FILE.*/d tox.ini

%pyproject_patch_dependency coverage:ignore
%pyproject_patch_dependency reno:ignore
%pyproject_patch_dependency eventlet:ignore

# see check section below
sed -i '\|eventlet\.hubs\.get_hub()|d' tox.ini

%generate_buildrequires
%if 0%{?with_doc}
%pyproject_buildrequires -t -e %{default_toxenv},docs
%else
%pyproject_buildrequires -t -e %{default_toxenv}
%endif

%build
%pyproject_wheel

%install
%pyproject_install

%if 0%{?with_doc}
# generate html docs
PYTHONPATH="%{buildroot}/%{python3_sitelib}"
%tox -e docs
# remove the sphinx-build-3 leftovers
rm -rf doc/build/html/.{doctrees,buildinfo}
%endif

# Generate i18n files
# This invocation is os of course deprecated, I think the correct thing to do may be:
# pybabel compile -d %%{buildroot}%%{python3_sitelib}/oslo_log/locale -D oslo_log
# which will need a BR on babel.
python3 setup.py compile_catalog -d %{buildroot}%{python3_sitelib}/oslo_log/locale --domain oslo_log

# Install i18n .mo files (.po and .pot are not required)
install -d -m 755 %{buildroot}%{_datadir}
rm -f %{buildroot}%{python3_sitelib}/oslo_log/locale/*/LC_*/oslo_log*po
rm -f %{buildroot}%{python3_sitelib}/oslo_log/locale/*pot
mv %{buildroot}%{python3_sitelib}/oslo_log/locale %{buildroot}%{_datadir}/locale

# Find language files
%find_lang oslo_log --all-name


%check
%pyproject_verify_license
# skipping tests using eventlet as it's not available for python 3.13 and this functionality
# in oslo.log is unused in the client packages used in Fedora
# More genrally oslo.log is deprecating use of eventlet.
rm oslo_log/tests/unit/test_pipe_mutex.py
%tox -e %{default_toxenv}


%files -n python3-%{pkg_name}
%doc README.rst ChangeLog AUTHORS
%license LICENSE
%{python3_sitelib}/oslo_log
%{python3_sitelib}/*.dist-info
%{_bindir}/convert-json
%exclude %{python3_sitelib}/oslo_log/tests


%if 0%{?with_doc}
%files -n python-%{pkg_name}-doc
%doc doc/build/html
%license LICENSE
%endif


%files -n python3-%{pkg_name}-tests
%{python3_sitelib}/oslo_log/tests


%files -n python-%{pkg_name}-lang -f oslo_log.lang
%license LICENSE


%changelog
%autochangelog
