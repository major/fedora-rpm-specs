%bcond tests 1
%global         ansible_collection community.hashi_vault

Name:           ansible-collection-community-hashi_vault
Version:        7.1.0
Release:        %autorelease
Summary:        The %{ansible_collection} collection for Ansible

# See the LICENSES directory and the summary in the README
License:        GPL-3.0-or-later AND BSD-2-Clause
URL:            %{ansible_collection_url community hashi_vault}
Source:         https://github.com/ansible-collections/%{ansible_collection}/archive/refs/tags/%{version}.tar.gz
# build_ignore development files, tests, and docs
Patch:          build_ignore.patch


BuildArch:      noarch

BuildRequires:  ansible-packaging
%if %{with tests}
BuildRequires:  ansible-packaging-tests
BuildRequires:  pyproject-rpm-macros
BuildRequires:	python-azure-core
BuildRequires:	python-azure-identity
BuildRequires:	python-hvac
BuildRequires:	glibc-all-langpacks
%endif

%description
This package contains hashi_vault Ansible module which offers
a nice way to work with secrets in ansible. The secrets are stored
in compatible OpenBao secrets manager as OpenBao and others.


%prep
%autosetup -p1 -n community.hashi_vault-%{version}
find -type f ! -executable -name '*.py' -print -exec sed -i -e '1{\@^#!.*@d}' '{}' +
find -type f -executable -name '*.py' -print -exec sed -i -e '1{s@^#!.*@#!%{__python3}@}' '{}' +


%if %{with tests}
%generate_buildrequires
%pyproject_buildrequires -N tests/unit/requirements.txt
%endif


%build
%ansible_collection_build


%install
%ansible_collection_install


%check
%if %{with tests}
%ansible_test_unit
%endif


%files -f %{ansible_collection_filelist}
%license LICENSES
%doc README.md CHANGELOG.rst CHANGELOG.md


%changelog
%autochangelog
