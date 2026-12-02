%global realname cl

Name:		erlang-%{realname}
Version:	1.2.4
Release:	%autorelease
Summary:	OpenCL binding for Erlang
License:	MIT
URL:		https://github.com/tonyrog/%{realname}
VCS:		git:%{url}.git
Source:		%{url}/archive/cl-%{version}/%{realname}-%{version}.tar.gz
Patch:		erlang-cl-0001-Build-the-NIF-with-the-rebar3-port-compiler-plugin.patch
Patch:		erlang-cl-0002-Remove-handmade-makefile.patch
Patch:		erlang-cl-0003-Report-CL_MISALIGNED_SUB_BUFFER_OFFSET-as-an-error-a.patch
Patch:		erlang-cl-0004-Use-normalized-coordinates-with-the-repeat-sampler-i.patch
Patch:		erlang-cl-0005-Align-the-sub-buffer-in-cl_buffer-sub-to-the-device.patch
Patch:		erlang-cl-0006-Don-t-call-erlang-get_stacktrace-0-in-cl_SUITE.patch
Patch:		erlang-cl-0007-Don-t-run-edoc-and-dialyzer-after-the-tests.patch
BuildRequires:	erlang-edown
BuildRequires:	erlang-rebar3-pc
BuildRequires:	gcc
BuildRequires:	ocl-icd-devel
BuildRequires:	opencl-headers
# The tests run on the CPU with pocl, which isn't available for %%{ix86}
# and doesn't work on s390x: clCreateProgramWithBinary crashes there, and
# upstream doesn't support big-endian (https://github.com/pocl/pocl/issues/2129)
%ifnarch %{ix86} s390x
BuildRequires:	pocl
%endif
BuildSystem:	rebar3

%description
%{summary}.

%check
%ifnarch %{ix86} s390x
%{erlang3_test}
%endif

%files
%license COPYRIGHT
%doc README examples/
%{erlang_appdir}/

%changelog
%autochangelog
