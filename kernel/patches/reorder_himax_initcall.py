#!/usr/bin/env python3
"""
Corrige a ordem de device_initcall do driver de touch Himax quando compilado
built-in (=y em vez de =m).

O driver é dividido em dois objetos, controlados pela MESMA opção de config
(CONFIG_INPUT_HIMAX_V3_MMI):
  - himax_v3_mmi.o            -> driver "common" (genérico)
  - himax_v3_mmi_hx83102d.o   -> código específico do chip HX83102D, que
                                  registra o chip numa tabela global via
                                  himax_add_chip_dt() no seu próprio
                                  module_init()

O common lê essa tabela no probe (himax_get_ksym_idx()) e desiste
("no chip registered, please insmod ic.ko!") se ela ainda estiver vazia.

Como módulo (=m), o Android insmoda o IC antes do common (ordem controlada
por userspace) e funciona. Built-in (=y), ambos viram device_initcall(), e a
ordem de chamada passa a ser só a ordem de link no Kbuild -- onde o common
aparece ANTES do IC, fazendo o common rodar primeiro e falhar.

Este script apenas move a linha "obj-...+= himax_v3_mmi.o" (common) para
DEPOIS do bloco do IC (hx83102d), fazendo o IC linkar e inicializar primeiro.
"""
import sys

KBUILD = "drivers/input/touchscreen/himax_v3_mmi/Kbuild"
COMMON_LINE = "obj-$(CONFIG_INPUT_HIMAX_V3_MMI) += himax_v3_mmi.o"


def main(root):
    path = f"{root}/{KBUILD}"
    with open(path) as f:
        lines = f.readlines()

    matches = [i for i, l in enumerate(lines) if l.rstrip("\n") == COMMON_LINE]
    if len(matches) != 1:
        print(f"ERRO: esperava 1 ocorrência de '{COMMON_LINE}', achei {len(matches)}")
        sys.exit(1)

    idx = matches[0]
    line = lines.pop(idx)
    # anexa no fim do arquivo (depois do bloco "Support IC")
    if lines[-1].strip() == "":
        lines.append(line)
    else:
        lines.append("\n")
        lines.append(line)

    with open(path, "w") as f:
        f.writelines(lines)

    print("OK: reordenado. Novo conteúdo final do Kbuild:")
    print("".join(lines[-6:]))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
