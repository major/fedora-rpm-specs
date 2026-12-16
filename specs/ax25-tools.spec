# https://gcc.gnu.org/gcc-10/porting_to.html#common
# https://github.com/ve7fet/linuxax25/issues/7
%define _legacy_common_support 1

Name:		ax25-tools
Version:	1.1.0
Release:	%autorelease
Summary:	Tools used to configure an ax.25 enabled computer

License:	GPL-2.0-or-later
URL:		http://www.linux-ax25.org/wiki/LinuxAX25

# Official upstream is not active, moving to supported fork.
# https://github.com/ve7fet/linuxax25
Source0:	https://github.com/ve7fet/linuxax25/archive/ax25tools-%{version}.tar.gz

# this patch disabled the compilation of the legacy X/GUI tools in hdlcutil/
# which rely on linux/hdlcdrv.h (removed from modern kernel headers)
Patch:		ax25tools-disable-hdlcutil.patch
# rpmlint: missing-call-to-setgroups-before-setuid
Patch:		ax25tools-axspawn-setgroups.patch

BuildRequires:	automake
BuildRequires:	gcc
BuildRequires:	gcc-c++
BuildRequires:	libax25-devel
BuildRequires:	make
BuildRequires:	zlib-devel


%description
ax25-tools is a collection of tools that are used to configure an ax.25 enabled
computer. They will configure interfaces and assign callsigns to ports as well
as Net/ROM and ROSE configuration.  This package only contains the command
line programs; the GUI programs are contained in ax25-tools-x package.

 * m6pack - handle multiple 6pack TNCs on a single interface
 * ax25d - general purpose AX.25, NET/ROM and Rose daemon
 * axctl - configure/Kill running AX.25 connections
 * axparms - configure AX.25 interfaces
 * axspawn - allow automatic login to a Linux system
 * beacon - transmit periodic messages on an AX.25 port
 * bpqparms - configure BPQ ethernet devices
 * mheardd - display AX.25 calls recently heard
 * rxecho - transparently route AX.25 packets between ports
 * mheard - collect information about packet activity
 * dmascc_cfg - configure dmascc devices
 * sethdlc - get/set Linux HDLC packet radio modem driver port information
 * smmixer - get/set Linux soundcard packet radio modem driver mixer
 * kissattach - Attach a KISS or 6PACK interface
 * kissnetd - create a virtual network
 * kissparms - configure KISS TNCs
 * mkiss - attach multiple KISS interfaces
 * net2kiss - convert a network AX.25 driver to a KISS stream on a pty
 * netromd - send and receive NET/ROM routing messages
 * nodesave - saves NET/ROM routing information
 * nrattach - start a NET/ROM interface
 * nrparms - configure a NET/ROM interface
 * nrsdrv - KISS to NET/ROM serial converter
 * rsattach - start a ROSE interface
 * rsdwnlnk - user exit from the ROSE network
 * rsmemsiz - monitor the ROSE subsystem
 * rsusers.sh - monitor AX.25, NET/ROM and ROSE users
 * rsparms - configure a ROSE interface
 * rsuplnk - User entry into the ROSE network
 * rip98d - RIP98 routing daemon
 * ttylinkd - TTYlink daemon for AX.25, NET/ROM, ROSE and IP
 * ax25_call - Make an AX.25 connection
 * netrom_call - Make a NET/ROM connection
 * rose_call - Make a ROSE connection
 * tcp_call - Make a TCP connection
 * yamcfg - configure a YAM interface


%package docs
Summary:	Documentation for ax25-tools
BuildArch:	noarch

%description docs
ax25-tools is a collection of tools that are used to configure an ax.25 enabled
computer. This package contains the documentation for ax25-tools.


# 1.1.0 is the linuxax25 monorepo; only the ax25tools/ subproject is
# packaged here (libax25 and ax25apps are separate Fedora packages)
%prep
%autosetup -p1 -n linuxax25-ax25tools-%{version}


%build
cd ax25tools
./autogen.sh
%configure
%make_build


%install
cd ax25tools
%make_install

# upstream installs mheard.dat world-writable (0666)
chmod 664 $RPM_BUILD_ROOT%{_localstatedir}/ax25/mheard/mheard.dat

#don't include these twice
rm -rf $RPM_BUILD_ROOT%{_docdir}/ax25tools


%files
%doc ax25tools/AUTHORS ax25tools/ChangeLog
%doc ax25tools/doc/README*
%license ax25tools/COPYING
%{_bindir}/*
%if "%{_bindir}" != "%{_sbindir}"
%{_sbindir}/*
%endif
# upstream installs this empty file with 0666 perms; it is only a
# placeholder for runtime data, so do not own its contents
%ghost %{_localstatedir}/ax25/mheard/mheard.dat
%dir %{_localstatedir}/ax25/mheard/
%config(noreplace) %{_sysconfdir}/ax25/ax25.profile
%config(noreplace) %{_sysconfdir}/ax25/ax25d.conf
%config(noreplace) %{_sysconfdir}/ax25/axports
%config(noreplace) %{_sysconfdir}/ax25/axspawn.conf
%config(noreplace) %{_sysconfdir}/ax25/nrbroadcast
%config(noreplace) %{_sysconfdir}/ax25/nrports
%config(noreplace) %{_sysconfdir}/ax25/rip98d.conf
%config(noreplace) %{_sysconfdir}/ax25/rsports
%config(noreplace) %{_sysconfdir}/ax25/rxecho.conf
%config(noreplace) %{_sysconfdir}/ax25/ttylinkd.conf


%files docs
%doc ax25tools/COPYING
%{_mandir}/man?/*

%changelog
%autochangelog
