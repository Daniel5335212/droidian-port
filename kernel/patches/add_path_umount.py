#!/usr/bin/env python3
"""Adiciona path_umount() ao kernel 4.19 (bengal).

O KernelSU-Next (recurso de "umount" dos módulos) precisa de uma função
path_umount(), que só existe em kernels mais novos (a partir do
refactor upstream de ksys_umount). Esse script extrai essa parte do
ksys_umount() já existente em fs/namespace.c, sem mudar o comportamento
de ninguém que já chama ksys_umount().

Uso: python3 add_path_umount.py <diretorio-do-kernel>
"""
import sys

root = sys.argv[1] if len(sys.argv) > 1 else "."

# 1) fs/internal.h: declara o protótipo.
internal_h = f"{root}/fs/internal.h"
with open(internal_h) as f:
    s = f.read()
needle = "extern void __init mnt_init(void);\n"
assert needle in s, "fs/internal.h mudou, ajustar o script"
if "int path_umount(struct path *path, int flags);" not in s:
    s = s.replace(needle, needle + "int path_umount(struct path *path, int flags);\n")
    with open(internal_h, "w") as f:
        f.write(s)

# 2) fs/namespace.c: separa ksys_umount() em can_umount()/path_umount().
namespace_c = f"{root}/fs/namespace.c"
with open(namespace_c) as f:
    s = f.read()

old = (
    "int ksys_umount(char __user *name, int flags)\n"
    "{\n"
    "\tstruct path path;\n"
    "\tstruct mount *mnt;\n"
    "\tint retval;\n"
    "\tint lookup_flags = 0;\n"
    "\n"
    "\tif (flags & ~(MNT_FORCE | MNT_DETACH | MNT_EXPIRE | UMOUNT_NOFOLLOW))\n"
    "\t\treturn -EINVAL;\n"
    "\n"
    "\tif (!may_mount())\n"
    "\t\treturn -EPERM;\n"
    "\n"
    "\tif (!(flags & UMOUNT_NOFOLLOW))\n"
    "\t\tlookup_flags |= LOOKUP_FOLLOW;\n"
    "\n"
    "\tretval = user_path_mountpoint_at(AT_FDCWD, name, lookup_flags, &path);\n"
    "\tif (retval)\n"
    "\t\tgoto out;\n"
    "\tmnt = real_mount(path.mnt);\n"
    "\tretval = -EINVAL;\n"
    "\tif (path.dentry != path.mnt->mnt_root)\n"
    "\t\tgoto dput_and_out;\n"
    "\tif (!check_mnt(mnt))\n"
    "\t\tgoto dput_and_out;\n"
    "\tif (mnt->mnt.mnt_flags & MNT_LOCKED) /* Check optimistically */\n"
    "\t\tgoto dput_and_out;\n"
    "\tretval = -EPERM;\n"
    "\tif (flags & MNT_FORCE && !capable(CAP_SYS_ADMIN))\n"
    "\t\tgoto dput_and_out;\n"
    "\n"
    "\tretval = do_umount(mnt, flags);\n"
    "dput_and_out:\n"
    "\t/* we mustn't call path_put() as that would clear mnt_expiry_mark */\n"
    "\tdput(path.dentry);\n"
    "\tmntput_no_expire(mnt);\n"
    "\n"
    "out:\n"
    "\treturn retval;\n"
    "}\n"
)

new = (
    "static int can_umount(const struct path *path, int flags)\n"
    "{\n"
    "\tstruct mount *mnt = real_mount(path->mnt);\n"
    "\n"
    "\tif (flags & ~(MNT_FORCE | MNT_DETACH | MNT_EXPIRE | UMOUNT_NOFOLLOW))\n"
    "\t\treturn -EINVAL;\n"
    "\tif (!may_mount())\n"
    "\t\treturn -EPERM;\n"
    "\tif (path->dentry != path->mnt->mnt_root)\n"
    "\t\treturn -EINVAL;\n"
    "\tif (!check_mnt(mnt))\n"
    "\t\treturn -EINVAL;\n"
    "\tif (mnt->mnt.mnt_flags & MNT_LOCKED) /* Check optimistically */\n"
    "\t\treturn -EINVAL;\n"
    "\tif (flags & MNT_FORCE && !capable(CAP_SYS_ADMIN))\n"
    "\t\treturn -EPERM;\n"
    "\treturn 0;\n"
    "}\n"
    "\n"
    "int path_umount(struct path *path, int flags)\n"
    "{\n"
    "\tstruct mount *mnt = real_mount(path->mnt);\n"
    "\tint ret;\n"
    "\n"
    "\tret = can_umount(path, flags);\n"
    "\tif (!ret)\n"
    "\t\tret = do_umount(mnt, flags);\n"
    "\n"
    "\t/* we mustn't call path_put() as that would clear mnt_expiry_mark */\n"
    "\tdput(path->dentry);\n"
    "\tmntput_no_expire(mnt);\n"
    "\treturn ret;\n"
    "}\n"
    "\n"
    "int ksys_umount(char __user *name, int flags)\n"
    "{\n"
    "\tstruct path path;\n"
    "\tint lookup_flags = 0;\n"
    "\tint retval;\n"
    "\n"
    "\tif (!(flags & UMOUNT_NOFOLLOW))\n"
    "\t\tlookup_flags |= LOOKUP_FOLLOW;\n"
    "\n"
    "\tretval = user_path_mountpoint_at(AT_FDCWD, name, lookup_flags, &path);\n"
    "\tif (retval)\n"
    "\t\treturn retval;\n"
    "\treturn path_umount(&path, flags);\n"
    "}\n"
)

assert old in s, "fs/namespace.c mudou, ajustar o script"
if "int path_umount(struct path *path, int flags)" not in s:
    s = s.replace(old, new)
    with open(namespace_c, "w") as f:
        f.write(s)

print("path_umount adicionado com sucesso.")
