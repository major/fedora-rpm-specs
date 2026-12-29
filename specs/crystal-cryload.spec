%bcond check 1
%bcond debug 1

%{!?crystal_arches: %global crystal_arches x86_64 aarch64}

%global shard_name cryload

Name:           crystal-%{shard_name}
Version:        6.1.0
Release:        %autorelease
Summary:        Multi-core HTTP benchmarking and load testing tool for CI/CD

License:        MIT
URL:            https://github.com/sdogruyol/cryload
Source0:        %{url}/archive/v%{version}/%{shard_name}-%{version}.tar.gz
# Accept connect_failed alongside connect_refused in offline Mock/Koji chroots
Patch0:         cryload-6.1.0-mock-connect-category.patch

ExclusiveArch:  %{crystal_arches}

BuildRequires:  crystal-rpm-macros
BuildRequires:  crystal >= 1.21.0
# Required by compile-time `shards version` macro in src/cryload/version.cr
BuildRequires:  shards
%if %{with check}
BuildRequires:  openssl
%endif

%global _description %{expand:
HTTP load testing for CI/CD with multi-core execution, coordinated-omission
correction, single-binary deployment, and JSON output.
}

%description %{_description}

%package -n %{shard_name}
Summary:        %{summary}
Provides:       %{name} = %{version}-%{release}

%description -n %{shard_name} %{_description}

%prep
%crystal_setup -p1 -n %{shard_name}-%{version}

%build
mkdir -p bin
%crystal_build -o bin/%{shard_name} src/main.cr

%install
%crystal_install -b bin/%{shard_name}

%check
%if %{with check}
%crystal_check
%endif

%files -n %{shard_name}
%license LICENSE
%doc CHANGELOG.md README.md
%{_bindir}/%{shard_name}

%changelog
%autochangelog
