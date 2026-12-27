%bcond check 1
%bcond debug 1

%{!?crystal_arches: %global crystal_arches x86_64 aarch64}

%global shard_name db

Name:           crystal-%{shard_name}
Version:        0.15.0
Release:        %autorelease
Summary:        Common DB API for Crystal

License:        MIT
URL:            https://github.com/crystal-lang/crystal-db
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz

ExclusiveArch:  %{crystal_arches} noarch
BuildArch:      noarch

BuildRequires:  crystal-rpm-macros
BuildRequires:  crystal >= 1.0.0
BuildRequires:  crystal < 2.0.0

Requires:       crystal >= 1.0.0
Requires:       crystal < 2.0.0

%description
Common DB API for Crystal. A database-specific driver is required to
access a database. This package provides the %{shard_name} library for
Crystal.

%prep
%crystal_setup -n %{name}-%{version}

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
%doc %{crystal_shards_dir}/%{shard_name}-%{version}/CHANGELOG.md
%doc %{crystal_shards_dir}/%{shard_name}-%{version}/README.md
%crystal_files

%changelog
%autochangelog
