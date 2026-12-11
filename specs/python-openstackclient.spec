# There is circular dependency with just about all of openstack and docs
%bcond_with bootstrap

%global sources_gpg 1
%global sources_gpg_sign 0x7f0f63951535b4d12d3fa55dece58d3984d688d7

# Command name
%global cname openstack

# library name
%global sname %{cname}client


%global _description %{expand:
python-%{sname} is a unified command-line client for the OpenStack APIs.
It is a thin wrapper to the stock python-*client modules that implement the
actual REST API client actions.}

Name:             python-%{sname}
Version:          10.6.0
Release:          %autorelease
Summary:          OpenStack Command-line Client

License:          Apache-2.0
URL:              http://launchpad.net/%{name}
Source0:          https://tarballs.openstack.org/%{name}/python_%{sname}-%{version}.tar.gz

Source10:         openstack-completion.service  
Source11:         openstack-completion.service.8
Source13:         openstack-completion-wrapper  
Source14:         sysusers.conf

# Required for tarball sources verification
%if 0%{?sources_gpg} == 1
Source101:        https://tarballs.openstack.org/%{name}/python_%{sname}-%{version}.tar.gz.asc
Source102:        https://releases.openstack.org/_static/%{sources_gpg_sign}.txt
%endif

BuildArch:        noarch

BuildRequires:    python%{python3_pkgversion}-devel
Buildrequires:    systemd-rpm-macros

# Required for tarball sources verification
%if 0%{?sources_gpg} == 1
BuildRequires:    openpgpverify
%endif

BuildRequires:    git-core


%description %_description


%package -n python%{python3_pkgversion}-%{sname}
Summary:          OpenStack Command-line Client

BuildRequires:    python3-babel

Requires:         python-%{sname}-lang = %{version}-%{release}
Recommends:       bash-completion


%description -n python%{python3_pkgversion}-%{sname} %_description


%if %{without bootstrap}
%package -n python-%{sname}-doc
Summary:          Documentation for OpenStack Command-line Client

Requires: python3-%{sname} = %{version}-%{release}


%description -n python-%{sname}-doc %_description

This package contains auto-generated documentation.
%endif


%package  -n python-%{sname}-lang
Summary:   Translation files for Openstackclient


%description -n python-%{sname}-lang
Translation files for Openstackclient


%prep
# Required for tarball sources verification
%if 0%{?sources_gpg} == 1
%{openpgpverify}  --keyring=%{SOURCE102} --signature=%{SOURCE101} --data=%{SOURCE0}
%endif
%autosetup -n python_%{sname}-%{version} -S git

cp -p %{SOURCE10} %{SOURCE11} %{SOURCE13} %{SOURCE14} .

sed -i /^[[:space:]]*-c{env:.*_CONSTRAINTS_FILE.*/d tox.ini
sed -i '/sphinx-build/ s/-W//' tox.ini
sed -i '/whereto*/d' tox.ini

%pyproject_patch_dependency coverage:ignore
%pyproject_patch_dependency hacking:ignore
rm openstackclient/tests/unit/test_hacking.py
%pyproject_patch_dependency tempest:ignore
%pyproject_patch_dependency osprofiler:ignore
%pyproject_patch_dependency tempest:ignore
%pyproject_patch_dependency whereto:ignore
%pyproject_patch_dependency reno:ignore

# autocomplete docs are optional per package add these back 
# if they exist in fedora/epel

%pyproject_patch_dependency python-cyborgclient:ignore
%pyproject_patch_dependency python-zunclient:ignore
%pyproject_patch_dependency python-watcherclient:ignore
%pyproject_patch_dependency python-ironic-inspector-client:ignore
%pyproject_patch_dependency python-designateclient:ignore


%generate_buildrequires
%if %{without bootstrap}
%pyproject_buildrequires -t -e %{default_toxenv},docs
%else
%pyproject_buildrequires -t -e %{default_toxenv}
%endif


%build
%pyproject_wheel


%install
%pyproject_install

%pyproject_save_files -l %{sname}

# Generate i18n files
%{__python3} setup.py compile_catalog -d %{buildroot}%{python3_sitelib}/%{sname}/locale --domain openstackclient


%if %{without bootstrap}
export PYTHONPATH=.
%tox -e docs
sphinx-build -b man doc/source doc/build/man
install -p -D -m 644 doc/build/man/%{cname}.1 %{buildroot}%{_mandir}/man1/%{cname}.1

# Fix hidden-file-or-dir warnings
rm -fr doc/build/html/.doctrees doc/build/html/.buildinfo doc/build/html/.htaccess
%endif

# Install i18n .mo files (.po and .pot are not required)
install -d -m 755 %{buildroot}%{_datadir}

rm -f %{buildroot}%{python3_sitelib}/%{sname}/locale/*/LC_*/%{sname}*po
rm -f %{buildroot}%{python3_sitelib}/%{sname}/locale/*pot

mv %{buildroot}%{python3_sitelib}/%{sname}/locale %{buildroot}%{_datadir}/locale
rm -rf %{buildroot}%{python3_sitelib}/%{sname}/locale
sed -i '\|%{python3_sitelib}/%{sname}/locale\(/.*\)\?$|d' %{pyproject_files}

# Find language files
%find_lang %{sname} --all-name

# Install bash-completion service
install -Dpm 0644 openstack-completion.service \
    %{buildroot}%{_unitdir}/openstack-completion.service
install -Dpm 0644 openstack-completion-wrapper \
    %{buildroot}%{_datadir}/bash-completion/completions/openstack
install -Dpm 0644 sysusers.conf \
    %{buildroot}%{_sysusersdir}/openstack-completion.conf
install -Dpm 0644 openstack-completion.service.8 \
    %{buildroot}%{_mandir}/man8/openstack-completion.service.8
install -dm 0755 %{buildroot}%{_sharedstatedir}/openstack-client


%check
%pyproject_verify_license
export PYTHON=%{__python3}
%tox -e %{default_toxenv} -- -- --exclude-regex 'openstackclient.tests.unit.common.test_module.TestModuleList.*'


%files -n python%{python3_pkgversion}-%{sname} -f %{pyproject_files}
%license LICENSE
%doc README.rst ChangeLog
%{_bindir}/%{cname}
%if %{without bootstrap}
%{_mandir}/man1/%{cname}.1*
%endif
%dir %{_datadir}/bash-completion
%dir %{_datadir}/bash-completion/completions
%{_datadir}/bash-completion/completions/openstack
%{_unitdir}/openstack-completion.service
%{_sysusersdir}/openstack-completion.conf
%dir %attr(0755, openstack-completion, openstack-completion) %{_sharedstatedir}/openstack-client
%ghost %attr(0644, openstack-completion, openstack-completion) %{_sharedstatedir}/openstack-client/bash-completion
%{_mandir}/man8/openstack-completion.service.8*
# Do not exclude the tests from package - magnumclient imports them.

%if %{without bootstrap}
%files -n python-%{sname}-doc
%license LICENSE
%doc doc/build/html
%endif


%files -n python-%{sname}-lang -f %{sname}.lang
%license LICENSE


%changelog
%autochangelog
