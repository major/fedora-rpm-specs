%bcond debug 1
%bcond check 1

%{!?crystal_arches: %global crystal_arches x86_64 aarch64}

%global shard_name radix

Name:           crystal-%{shard_name}
Version:        0.4.1
Release:        %autorelease
Summary:        Radix tree implementation for Crystal

License:        MIT
URL:            https://github.com/luislavena/radix
Source0:        %{url}/archive/v%{version}/%{shard_name}-%{version}.tar.gz

ExclusiveArch:  %{crystal_arches} noarch
BuildArch:      noarch

BuildRequires:  crystal-rpm-macros
BuildRequires:  crystal >= 0.35.0

Requires:       crystal >= 0.35.0

Provides:       crystal-shard(%{shard_name}) = %{version}

%description
Radix tree implementation for the Crystal programming language.

This package provides the %{shard_name} library for Crystal.

%prep
%crystal_setup -n %{shard_name}-%{version}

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
