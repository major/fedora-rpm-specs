%global sources_gpg 1
%global sources_gpg_sign 0x7f0f63951535b4d12d3fa55dece58d3984d688d7
%global pypi_name keystoneauth1

%global _description %{expand:
Keystoneauth provides a standard way to do authentication and service requests
within the OpenStack ecosystem. It is designed for use in conjunction with
the existing OpenStack clients and for simplifying the process of writing
new clients.}

%global with_doc 1

Name:       python-%{pypi_name}
Version:    5.20.0
Release:    %autorelease
Summary:    Authentication Library for OpenStack Clients
License:    Apache-2.0
URL:        https://pypi.io/pypi/%{pypi_name}
Source0:    https://tarballs.openstack.org/keystoneauth/keystoneauth1-%{version}.tar.gz
# Required for tarball sources verification
%if 0%{?sources_gpg} == 1
Source101:        https://tarballs.openstack.org/keystoneauth/keystoneauth1-%{version}.tar.gz.asc
Source102:        https://releases.openstack.org/_static/%{sources_gpg_sign}.txt
%endif

BuildArch:     noarch

BuildRequires: git-core
BuildRequires: python3-devel


# Required for tarball sources verification
%if 0%{?sources_gpg} == 1
BuildRequires: openpgpverify
%endif


%description %_description


%pyproject_extras_subpkg -n python3-%{pypi_name} kerberos saml2 oauth1 betamax


%package -n     python3-%{pypi_name}
Summary:        Authentication Libarary for OpenStack Identity


%description -n python3-%{pypi_name} %{_description}


%if 0%{?with_doc}
%package -n python-%{pypi_name}-doc
Summary:    Documentation for OpenStack Identity Authentication Library


%description -n python-%{pypi_name}-doc
Documentation for OpenStack Identity Authentication Library
%endif


%prep
# Required for tarball sources verification
%if 0%{?sources_gpg} == 1
%{openpgpverify}  --keyring=%{SOURCE102} --signature=%{SOURCE101} --data=%{SOURCE0}
%endif
%autosetup -n %{pypi_name}-%{version} -S git

sed -i '/sphinx.ext.intersphinx.*$/d'  doc/source/conf.py

sed -i /.*-c{env:TOX_CONSTRAINTS_FILE.*/d tox.ini
sed -i '/sphinx-build/ s/-W//' tox.ini

%pyproject_patch_dependency coverage:ignore
%pyproject_patch_dependency hacking:ignore
%pyproject_patch_dependency reno:ignore
%pyproject_patch_dependency flake8-docstrings:ignore
%pyproject_patch_dependency flake8-import-order:ignore
%pyproject_patch_dependency bandit:ignore
%pyproject_patch_dependency osprofiler:ignore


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

%pyproject_save_files -l keystoneauth1

%if 0%{?with_doc}
# generate html docs
export PYTHONPATH=.
# Disabling warning-is-error because of issue with python2 giving a warning:
# "The config value `apidoc_module_dir' has type `unicode', expected to ['str']."
%tox -e docs
rm -rf doc/build/html/.buildinfo
%endif


%check
%pyproject_verify_license
%tox -e %{default_toxenv} -- -- --exclude-regex '(.*test_keystoneauth_betamax_fixture)'


%files -n python3-%{pypi_name} -f %{pyproject_files}
%doc README.rst ChangeLog
%license LICENSE


%if 0%{?with_doc}
%files -n python-%{pypi_name}-doc
%license LICENSE
%doc doc/build/html
%endif


%changelog
%autochangelog
