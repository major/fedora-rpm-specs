%bcond_without check
%bcond_without debug

%{!?crystal_arches: %global crystal_arches x86_64 aarch64}

%global shard_name habitat

Name:           crystal-%{shard_name}
Version:        0.4.9
Release:        %autorelease
Summary:        Easily configure settings for Crystal projects

License:        MIT
URL:            https://github.com/luckyframework/habitat
Source0:        %{url}/archive/v%{version}/%{shard_name}-%{version}.tar.gz

ExclusiveArch:  %{crystal_arches} noarch
BuildArch:      noarch

BuildRequires:  crystal-rpm-macros
BuildRequires:  crystal >= 1.4.0
BuildRequires:  shards

Requires:       crystal >= 1.4.0

Provides:       crystal-shard(%{shard_name}) = %{version}

%description
Easily configure settings for Crystal projects.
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
%doc %{crystal_shards_dir}/%{shard_name}-%{version}/README.md
%crystal_files

%changelog
%autochangelog
