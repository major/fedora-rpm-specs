%bcond check 1
%bcond debug 1

%{!?crystal_arches: %global crystal_arches x86_64 aarch64}

%global shard_name http-client-digest_auth

Name:           crystal-%{shard_name}
Version:        0.6.0
Release:        %autorelease
Summary:        Digest Access Authentication for Crystal HTTP::Client

License:        MIT
URL:            https://github.com/mamantoha/http-client-digest_auth
Source0:        %{url}/archive/v%{version}/%{shard_name}-%{version}.tar.gz

ExclusiveArch:  %{crystal_arches} noarch
BuildArch:      noarch

BuildRequires:  crystal-rpm-macros
BuildRequires:  crystal >= 0.36.0
# Required by compile-time `shards version` macro in src/http-client-digest_auth.cr
BuildRequires:  shards

Requires:       crystal >= 0.36.0
Requires:       shards

%description
Digest Access Authentication for Crystal HTTP::Client.

%prep
%crystal_setup -n %{shard_name}-%{version}
rm -rf -- .editorconfig

%build
# Library package; sources are installed for dependent shards and applications

%install
%crystal_install_lib

%check
%if %{with check}
%crystal_check
%endif

%files
%license %{crystal_shards_dir}/%{shard_name}-%{version}/LICENSE
%doc %{crystal_shards_dir}/%{shard_name}-%{version}/README.md
%crystal_files

%changelog
%autochangelog
