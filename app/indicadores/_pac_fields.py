"""Fragmentos SQL reutilizados nos detalhes dos indicadores."""

# JOINs padrão para trazer nome/CNS/CPF/telefone/idade/equipe/UBS do paciente.
# Use precedido de LATERAL ou como LEFT JOIN — aqui oferecemos como subselect
# a ser agregado aos SELECTs de detalhe de cada indicador.

PAC_JOIN = """
LEFT JOIN tb_fat_cidadao_pec  c  ON c.co_seq_fat_cidadao_pec = gp.co_fat_cidadao_pec
LEFT JOIN tb_dim_tempo        tn ON tn.co_seq_dim_tempo      = c.co_dim_tempo_nascimento
LEFT JOIN tb_dim_equipe       eq ON eq.co_seq_dim_equipe     = c.co_dim_equipe_vinc
LEFT JOIN tb_dim_unidade_saude us ON us.co_seq_dim_unidade_saude = c.co_dim_unidade_saude_vinc
"""

PAC_SELECT = """
    gp.co_fat_cidadao_pec AS id,
    c.no_cidadao, c.nu_cns, c.nu_cpf_cidadao AS nu_cpf,
    c.nu_telefone_celular AS telefone,
    tn.dt_registro AS dt_nascimento,
    eq.no_equipe, eq.nu_ine,
    us.no_unidade_saude, us.nu_cnes
"""
