%bcond check 1
%bcond debug 1

%{!?crystal_arches: %global crystal_arches x86_64 aarch64}

%global shard_name cookie_jar

Name:           crystal-%{shard_name}
Version:        0.2.0
Release:        %autorelease
Summary:        Standalone HTTP cookie jar for Crystal stdlib HTTP types

License:        MIT
URL:            https://github.com/mamantoha/http-cookie_jar
Source0:        %{url}/archive/v%{version}/%{shard_name}-%{version}.tar.gz

ExclusiveArch:  %{crystal_arches} noarch
BuildArch:      noarch

BuildRequires:  crystal-rpm-macros
BuildRequires:  crystal >= 1.2.0
# Required by compile-time `shards version` macro in src/http/cookie_jar/version.cr
BuildRequires:  shards

Requires:       crystal >= 1.2.0
Requires:       shards

Provides:       crystal-shard(%{shard_name}) = %{version}

%description
Standalone HTTP cookie jar for Crystal stdlib HTTP types.

%prep
%crystal_setup -n http-%{shard_name}-%{version}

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
