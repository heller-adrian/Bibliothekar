# TrueNAS catalog deployment profile

Bibliothekar uses the same image and version for both profiles. This guide describes the profile intended for catalog submission. Official catalog acceptance is pending.

## Standard profile

Use [the standard Compose example](../compose.example.yaml) with `KAMERA_SOURCE_HELPER_ENABLED=false`. The supervisor and web process run as UID/GID 568. Grant that account access to the selected datasets using the existing ownership or ACL policy.

| Mount | Access | Purpose |
| --- | --- | --- |
| `/appdata` | read/write | Configuration, databases and logs |
| `/workspace` | read/write | Verified backups and working media |
| `/main-library` | read-only | Main archive |
| `/sources/nas` | read-only | Inbox or existing source folders |
| `/sources/import` | read-only, optional | Existing supported backup folders |
| Additional archive roots | read-only, optional | Separate managed libraries |

Use [the NAS source overlay](../compose.nas-source.yaml) to bind an inbox dataset. Copy photos to that inbox over SMB from another computer and choose the folder in **Import & Review → Back up a source**. The application can read the inbox but cannot change its contents. Mount an existing backup dataset at `/sources/import` to make it selectable as **Existing backups**.

Folder imports use source SHA-256 checksums to look up potential duplicates in the registered catalogues. Bibliothekar verifies only the matching retained copies before skipping source files. A separate archive scan checks the whole archive for changes. If a matching copy has changed or its storage is unavailable, the import reports the affected path and retains its safety checks.

The standard profile uses a read-only container filesystem, private bind mounts and no-new-privileges. It requires no privileged mode, host devices, udev mount, added capabilities or host mount propagation. Keep the archive read-only for additional libraries as well.

The web application blocks direct removable device and folder requests when the helper is disabled. Folder check and recovery jobs for regular storage remain available. Pending removable jobs are left queued until an enabled deployment is available.

## Optional local removable-media profile

Administrators can add [the removable-media overlay](../compose.removable.yaml) for a Custom App under their own control. It uses a root supervisor with a privileged, container-local helper. The web process runs as UID/GID 568. The helper verifies read-only mounts for both SD cards and USB drives. Existing 1.1.2 Custom Apps with `privileged: true` and `KAMERA_SOURCE_HELPER_ENABLED=true` can keep their deployment settings and change the image tag. The image defaults to UID/GID 0 for these installations. The standard Compose file selects UID/GID 568 explicitly and uses the same image. Keep the same application data and workspace when changing profiles and recreate the container to apply the new settings.

The helper mounts its temporary filesystem inside the container. Its mount identity is checked separately from the persistent AppData directory. If an older installation only recorded the temporary mount, Bibliothekar qualifies the underlying directory on its first folder-only start. Unexpected contents or a replacement of an already registered directory keep affected operations blocked.

## Restoring a copied AppData backup

Stop Bibliothekar before restoring a complete, matching AppData backup. Keep the original workspace and mount paths, plus a separate copy of the pre-restore data, SQLite sidecars and operation records. A file-level restore can preserve catalogue bytes while assigning new inodes to `config`, `database` and `logs`.

After restarting Bibliothekar, open **Repair options → Check restored AppData** in the storage recovery screen. Review the folders and libraries shown and confirm the matching backup. The confirmation is bound to the inspected data, library identities and unchanged mounts. Bibliothekar records the new identities and restarts verification. If the preview finds missing or inconsistent evidence, changed mounts or an unresolved write operation, use **Read-only recovery diagnosis** and preserve the original evidence.

Physical reader and USB drive insertion, removal and repeated reinsertion are manual acceptance checks on supported hardware. The automated device responses and mount-policy fixtures are synthetic.

The standard deployment choices follow the [TrueNAS app contribution guide](https://github.com/truenas/apps/blob/master/CONTRIBUTIONS.md) and [TrueNAS app storage documentation](https://www.truenas.com/docs/scale/apps/appsscreens/).

Release qualification for 1.1.3 and later runs the native ZFS startup, upgrade, cold backup, restore and image rollback scenarios for both profiles with the published 1.1.2 and RC3 images. The legacy fixture runs with the image's default user. The standard fixture runs as UID/GID 568 with all capabilities dropped. The stable workflow checks the same evidence and promotes the exact qualified prerelease digest after its source is merged into main.
