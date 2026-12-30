Name: moosefs
Summary: Distributed, scalable, fault tolerant file system
License: GPL-2.0-only
URL: http://www.moosefs.com/

Version: 4.59.3
Release: 1%{?dist}

Source0: https://repository.moosefs.com/src/moosefs-%{version}-1.tar.gz

BuildRequires: gcc
BuildRequires: make
BuildRequires: pkgconfig
BuildRequires: python3 >= 3.4
BuildRequires: systemd-rpm-macros

BuildRequires: fuse3-devel >= 3.2.1
BuildRequires: libpcap-devel
BuildRequires: zlib-devel

%global mfsgroup mfs
%global mfsuser  mfs
%global mfsconfdir  %{_sysconfdir}/mfs
%global mfsstatedir %{_localstatedir}/lib/mfs

%description
MooseFS is an Open Source, easy to deploy and maintain, distributed,
fault tolerant file system for POSIX compliant OSes.


%package master
Summary: MooseFS master (metadata) server

%description master
MooseFS master (metadata) server together with mfssupervisor utility.


%package metalogger
Summary: MooseFS metalogger (backup) server

%description metalogger
MooseFS metalogger (metadata replication) server.


%package chunkserver
Summary: MooseFS chunk (data) server

%description chunkserver
MooseFS data server.


%package client
Summary: MooseFS client (mount + block device)
Requires: libmfsio%{?_isa} = %{version}-%{release}

%description client
MooseFS client: mounting tool, block device manager and various utilities.


%package -n libmfsio
Summary: MooseFS I/O library

%description -n libmfsio
MooseFS I/O library. Enables client applications to talk to MooseFS
master- and chunk-servers.


%package -n libmfsio-devel
Summary: Development files for libmfsio
Requires: libmfsio%{?_isa} = %{version}-%{release}

%description -n libmfsio-devel
This package contains files necessary for developing programs using libmfsio.


%package cli
Summary: MooseFS CLI monitor
BuildArch: noarch

%description cli
MooseFS CLI monitoring utility.


%package gui
Summary: MooseFS GUI monitor
Requires: %{name}-cli = %{version}-%{release}

%description gui
MooseFS web-based GUI.


%package netdump
Summary: Network packet dump utility for MooseFS

%description netdump
MooseFS network packet dump utility, a'la tcpdump. Automatically decodes
packet headers and translates magic numbers into a human-readable format.


%prep
%autosetup -p1

# Create a sysusers.d config file
cat > %{name}.sysusers.conf << EOF
u %{mfsuser} - "MooseFS user" /run/mfs -
EOF


%conf
%configure \
	--localstatedir=%{_localstatedir}/lib \
	--with-default-user=%{mfsuser} \
	--with-default-group=%{mfsgroup} \
	--with-systemdsystemunitdir=%{_unitdir} \
	--with-rootsbindir=%{_bindir} \
	--disable-static


%build
%make_build


%install
%make_install

install -m 755 -d %{buildroot}%{_sysusersdir}/
install -m 644 %{name}.sysusers.conf %{buildroot}%{_sysusersdir}/%{name}.conf

# Replace absolute symlink with a relative one
LINK_FILE="%{buildroot}%{_bindir}/mount.moosefs"
if [ -L "${LINK_FILE}" ]; then
	LINK_TARGET="$(readlink "${LINK_FILE}")"
	if [ "${LINK_TARGET:0:1}" = "/" ]; then
		ln -srf "%{buildroot}${LINK_TARGET}" "${LINK_FILE}"
	fi
fi

# Copy sample config files
for FILE in %{buildroot}%{mfsconfdir}/*.cfg.sample; do
	BASENAME="$(basename --suffix ".sample" "${FILE}")"
	cp -a "${FILE}" "%{buildroot}%{mfsconfdir}/${BASENAME}"
done


%check
%make_build check


%post master
# MooseFS master needs a metadata file to be present. It will *NOT* create an empty file if it is missing.
if [ ! -f "%{mfsstatedir}/metadata.mfs" -a ! -f "%{mfsstatedir}/metadata.mfs.back" -a -f "%{mfsstatedir}/metadata.mfs.empty" ]; then
	# There's always a miniscule chance we'll run into a TOCTTOU issue here, so use --update=none for safety
	cp --preserve=all --update=none "%{mfsstatedir}/metadata.mfs.empty" "%{mfsstatedir}/metadata.mfs"
fi
%systemd_post moosefs-master.service moosefs-master@.service


%preun master
%systemd_preun moosefs-master.service moosefs-master@.service


%postun master
%systemd_postun moosefs-master.service moosefs-master@.service


%post metalogger
%systemd_post moosefs-metalogger.service moosefs-metalogger@.service


%preun metalogger
%systemd_preun moosefs-metalogger.service moosefs-metalogger@.service


%postun metalogger
%systemd_postun moosefs-metalogger.service moosefs-metalogger@.service


%post chunkserver
%systemd_post moosefs-chunkserver.service moosefs-chunkserver@.service


%preun chunkserver
%systemd_preun moosefs-chunkserver.service moosefs-chunkserver@.service


%postun chunkserver
%systemd_postun moosefs-chunkserver.service moosefs-chunkserver@.service


%post gui
%systemd_post moosefs-gui.service moosefs-gui@.service


%preun gui
%systemd_preun moosefs-gui.service moosefs-gui@.service


%postun gui
%systemd_postun moosefs-gui.service moosefs-gui@.service


# Helper macro to reduce repetitions
%define mfs_cfg(n:) %{expand:
%config(noreplace) %{mfsconfdir}/%{1}.cfg
                   %{mfsconfdir}/%{1}.cfg.sample
}


%files master
%license COPYING
%{_sysusersdir}/%{name}.conf
%{_bindir}/mfsmaster
%{_bindir}/mfsmetadump
%{_bindir}/mfsmetadirinfo
%{_bindir}/mfsmetasearch
%{_bindir}/mfsmetarestore
%{_bindir}/mfsstatsdump
%{_bindir}/mfssupervisor
%{_mandir}/man5/mfsexports.cfg.5*
%{_mandir}/man5/mfstopology.cfg.5*
%{_mandir}/man5/mfsipmap.cfg.5*
%{_mandir}/man5/mfsmaster.cfg.5*
%{_mandir}/man7/moosefs.7*
%{_mandir}/man8/mfsmaster.8*
%{_mandir}/man8/mfsmetarestore.8*
%{_mandir}/man8/mfsmetadump.8*
%{_mandir}/man8/mfsmetadirinfo.8*
%{_mandir}/man8/mfsmetasearch.8*
%{_mandir}/man8/mfsstatsdump.8*
%{_mandir}/man8/mfssupervisor.8*
%dir %{mfsconfdir}
%mfs_cfg mfsexports
%mfs_cfg mfstopology
%mfs_cfg mfsipmap
%mfs_cfg mfsmaster
%attr(770,%{mfsuser},%{mfsgroup}) %dir %{mfsstatedir}
%attr(660,%{mfsuser},%{mfsgroup})      %{mfsstatedir}/metadata.mfs.empty
%{_unitdir}/moosefs-master.service
%{_unitdir}/moosefs-master@.service


%files metalogger
%license COPYING
%{_sysusersdir}/%{name}.conf
%{_bindir}/mfsmetalogger
%{_mandir}/man5/mfsmetalogger.cfg.5*
%{_mandir}/man8/mfsmetalogger.8*
%dir %{mfsconfdir}
%mfs_cfg mfsmetalogger
%attr(770,%{mfsuser},%{mfsgroup}) %dir %{mfsstatedir}
%{_unitdir}/moosefs-metalogger.service
%{_unitdir}/moosefs-metalogger@.service


%files chunkserver
%license COPYING
%{_sysusersdir}/%{name}.conf
%{_bindir}/mfschunkserver
%{_bindir}/mfschunktool
%{_bindir}/mfschunkdbdump
%{_bindir}/mfscsstatsdump
%{_mandir}/man5/mfschunkserver.cfg.5*
%{_mandir}/man5/mfshdd.cfg.5*
%{_mandir}/man8/mfschunkserver.8*
%{_mandir}/man8/mfschunktool.8*
%{_mandir}/man8/mfschunkdbdump.8*
%{_mandir}/man8/mfscsstatsdump.8*
%dir %{mfsconfdir}
%mfs_cfg mfschunkserver
%mfs_cfg mfshdd
%attr(770,%{mfsuser},%{mfsgroup}) %dir %{mfsstatedir}
%{_unitdir}/moosefs-chunkserver.service
%{_unitdir}/moosefs-chunkserver@.service


%files client
%{_bindir}/mfsbdev
%{_bindir}/mfscheckfile
%{_bindir}/mfsdirinfo
%{_bindir}/mfsfileinfo
%{_bindir}/mfsfilerepair
%{_bindir}/mfsfilepaths
%{_bindir}/mfsmakesnapshot
%{_bindir}/mfsrmsnapshot
%{_bindir}/mfsappendchunks
%{_bindir}/mfsgetfacl
%{_bindir}/mfssetfacl
%{_bindir}/mfsgetsclass
%{_bindir}/mfssetsclass
%{_bindir}/mfscopysclass
%{_bindir}/mfsxchgsclass
%{_bindir}/mfsgettrashtime
%{_bindir}/mfssettrashtime
%{_bindir}/mfscopytrashtime
%{_bindir}/mfsgettrashretention
%{_bindir}/mfssettrashretention
%{_bindir}/mfscopytrashretention
%{_bindir}/mfsgeteattr
%{_bindir}/mfsseteattr
%{_bindir}/mfsdeleattr
%{_bindir}/mfscopyeattr
%{_bindir}/mfsgetquota
%{_bindir}/mfssetquota
%{_bindir}/mfsdelquota
%{_bindir}/mfscopyquota
%{_bindir}/mfschkarchive
%{_bindir}/mfsclrarchive
%{_bindir}/mfssetarchive
%{_bindir}/mfscreatesclass
%{_bindir}/mfsmodifysclass
%{_bindir}/mfsdeletesclass
%{_bindir}/mfsclonesclass
%{_bindir}/mfsrenamesclass
%{_bindir}/mfslistsclass
%{_bindir}/mfsimportsclass
%{_bindir}/mfscreatepattern
%{_bindir}/mfsdeletepattern
%{_bindir}/mfslistpattern
%{_bindir}/mfsgetgoal
%{_bindir}/mfssetgoal
%{_bindir}/mfscopygoal
%{_bindir}/mfsdiagtools
%{_bindir}/mfssnapshots
%{_bindir}/mfsfacl
%{_bindir}/mfssclass
%{_bindir}/mfstrashtime
%{_bindir}/mfstrashretention
%{_bindir}/mfseattr
%{_bindir}/mfsquota
%{_bindir}/mfsarchive
%{_bindir}/mfsscadmin
%{_bindir}/mfspatadmin
%{_bindir}/mfstrashtool
%{_bindir}/mfsmount
%{_bindir}/mount.moosefs
%{_mandir}/man1/mfscheckfile.1*
%{_mandir}/man1/mfsdirinfo.1*
%{_mandir}/man1/mfsfileinfo.1*
%{_mandir}/man1/mfsfilepaths.1*
%{_mandir}/man1/mfsfilerepair.1*
%{_mandir}/man1/mfsappendchunks.1*
%{_mandir}/man1/mfsmakesnapshot.1*
%{_mandir}/man1/mfsrmsnapshot.1*
%{_mandir}/man1/mfsgetfacl.1*
%{_mandir}/man1/mfssetfacl.1*
%{_mandir}/man1/mfsgetgoal.1*
%{_mandir}/man1/mfssetgoal.1*
%{_mandir}/man1/mfscopygoal.1*
%{_mandir}/man1/mfsgetsclass.1*
%{_mandir}/man1/mfssetsclass.1*
%{_mandir}/man1/mfscopysclass.1*
%{_mandir}/man1/mfsxchgsclass.1*
%{_mandir}/man1/mfscreatesclass.1*
%{_mandir}/man1/mfsmodifysclass.1*
%{_mandir}/man1/mfsdeletesclass.1*
%{_mandir}/man1/mfsclonesclass.1*
%{_mandir}/man1/mfsrenamesclass.1*
%{_mandir}/man1/mfsimportsclass.1*
%{_mandir}/man1/mfslistsclass.1*
%{_mandir}/man1/mfscreatepattern.1*
%{_mandir}/man1/mfsdeletepattern.1*
%{_mandir}/man1/mfslistpattern.1*
%{_mandir}/man1/mfsgettrashtime.1*
%{_mandir}/man1/mfssettrashtime.1*
%{_mandir}/man1/mfscopytrashtime.1*
%{_mandir}/man1/mfsgettrashretention.1*
%{_mandir}/man1/mfssettrashretention.1*
%{_mandir}/man1/mfscopytrashretention.1*
%{_mandir}/man1/mfsgeteattr.1*
%{_mandir}/man1/mfsseteattr.1*
%{_mandir}/man1/mfsdeleattr.1*
%{_mandir}/man1/mfscopyeattr.1*
%{_mandir}/man1/mfsgetquota.1*
%{_mandir}/man1/mfssetquota.1*
%{_mandir}/man1/mfsdelquota.1*
%{_mandir}/man1/mfscopyquota.1*
%{_mandir}/man1/mfschkarchive.1*
%{_mandir}/man1/mfsclrarchive.1*
%{_mandir}/man1/mfssetarchive.1*
%{_mandir}/man1/mfsfacl.1*
%{_mandir}/man1/mfsgoal.1*
%{_mandir}/man1/mfstrashtime.1*
%{_mandir}/man1/mfstrashretention.1*
%{_mandir}/man1/mfseattr.1*
%{_mandir}/man1/mfsquota.1*
%{_mandir}/man1/mfsarchive.1*
%{_mandir}/man1/mfssnapshots.1*
%{_mandir}/man1/mfsdiagtools.1*
%{_mandir}/man1/mfssclass.1*
%{_mandir}/man1/mfsscadmin.1*
%{_mandir}/man1/mfspatadmin.1*
%{_mandir}/man1/mfstools.1*
%{_mandir}/man8/mfsmount.8*
%{_mandir}/man5/mfsbdev.cfg.5*
%{_mandir}/man5/mfsmount.cfg.5*
%{_mandir}/man8/mfsbdev.8*
%{_mandir}/man8/mount.moosefs.8*
%dir %{mfsconfdir}
%mfs_cfg mfsmount


%files -n libmfsio
%license COPYING
%{_libdir}/libmfsio.so.1*


%files -n libmfsio-devel
%{_includedir}/mfsio.h
%{_libdir}/libmfsio.so


%files cli
%license COPYING
%{_bindir}/mfscli
%{_mandir}/man1/mfscli.1*


%files gui
%{_sysusersdir}/%{name}.conf
%{_bindir}/mfscgiserv
%{_bindir}/mfsgui
%{_mandir}/man5/mfsgui.cfg.5*
%{_mandir}/man8/mfsgui.8*
%dir %{mfsconfdir}
%mfs_cfg mfsgui
%attr(770,%{mfsuser},%{mfsgroup}) %dir %{mfsstatedir}
%{_unitdir}/moosefs-gui.service
%{_unitdir}/moosefs-gui@.service
%{_datadir}/mfscgi


%files netdump
%license COPYING
%{_bindir}/mfsnetdump
%{_mandir}/man8/mfsnetdump.8*


%changelog
* Tue Dec 29 2026 Artur Frenszek-Iwicki <fedora@svgames.pl> - 4.59.3-1
- Update to v4.59.3

* Mon Dec 14 2026 Artur Frenszek-Iwicki <fedora@svgames.pl> - 4.59.2-4
- Move ./configure call to conf section

* Tue Nov 24 2026 Artur Frenszek-Iwicki <fedora@svgames.pl> - 4.59.2-3
- Remove unused Requires
- Call systemd scriptlets on multiple services at once

* Sat Oct 10 2026 Artur Frenszek-Iwicki <fedora@svgames.pl> - 4.59.2-2
- Remove most post-install scripts in favor of %%attr and %%config(noreplace)
- Remove obsolete scriptlets

* Fri Apr 10 2026 Agata Kruszona-Zawadzka <fedora@moosefs.com> - 4.58.4-1
- initial spec file for Fedora, based on MooseFS's universal spec file
