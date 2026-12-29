Name:           mcp-bodhi
Version:        1.0.0
Release:        %autorelease
Summary:        MCP server for Fedora Bodhi
License:        Apache-2.0
URL:            https://github.com/lemenkov/mcp-bodhi
Source:         %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
BuildArch:      noarch
BuildRequires:  systemd-rpm-macros
BuildSystem:    pyproject
BuildOption(install): -l mcp_bodhi
# Also make it installable as python3-mcp-bodhi
%py_provides    python3-%{name}

%description
An MCP (Model Context Protocol) server that exposes the Fedora Bodhi update
system as read-only MCP tools (list updates, releases and comments). It is a
read-only client of the public Bodhi API.

%install -a
install -Dpm0644 mcp-bodhi.service %{buildroot}%{_unitdir}/%{name}.service

%post
%systemd_post %{name}.service

%preun
%systemd_preun %{name}.service

%postun
%systemd_postun_with_restart %{name}.service

%files -f %{pyproject_files}
%doc README.md
%{_bindir}/mcp-bodhi
%{_unitdir}/%{name}.service

%changelog
%autochangelog
