# Schema e-SUS APS (descoberto automaticamente)

Total de tabelas relevantes: **145**

## `tb_atend`  (~130,420 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_atend` | bigint | NO |
| `dt_fim` | timestamp without time zone | YES |
| `dt_inicio` | timestamp without time zone | NO |
| `qt_referencia` | bigint | YES |
| `st_atend` | bigint | NO |
| `co_agendado` | bigint | YES |
| `co_responsavel` | bigint | YES |
| `co_classificacao_risco` | bigint | YES |
| `co_prontuario` | bigint | NO |
| `co_unidade_saude` | bigint | NO |
| `co_atend_prof` | bigint | YES |
| `dt_encaminhamento` | timestamp without time zone | YES |
| `st_fechado_automaticamente` | integer | YES |
| `nu_responsavel_anterior` | bigint | YES |
| `co_unico_atend` | character varying | YES |
| `tp_local_atend` | bigint | YES |
| `st_registro_tardio` | integer | NO |
| `no_justificativa_reg_tardio` | character varying | YES |
| `dt_criacao_registro` | timestamp with time zone | YES |
| `dt_ultima_alteracao_status` | timestamp without time zone | NO |
| `co_equipe` | bigint | YES |
| `st_atend_revisao` | bigint | YES |

## `tb_atend_obs`  (~15 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_atend_obs` | bigint | NO |
| `co_atend_prof_iniciador` | bigint | NO |
| `st_finalizado` | integer | NO |
| `co_atend_prof_finalizador` | bigint | YES |

## `tb_atend_obs_plano_cuidado`  (~34 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_atend_obs_plano_cuidado` | bigint | NO |
| `co_atend_prof_obs` | bigint | NO |
| `ds_descricao` | text | YES |
| `dt_descricao` | timestamp without time zone | YES |

## `tb_atend_prof`  (~190,339 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_atend_prof` | bigint | NO |
| `dt_fim` | timestamp without time zone | YES |
| `dt_inicio` | timestamp without time zone | YES |
| `co_atend` | bigint | NO |
| `co_atend_prof_tipo_encam_intrn` | bigint | YES |
| `co_lotacao` | bigint | YES |
| `tp_atend_prof` | bigint | NO |
| `st_atend_prof` | bigint | NO |
| `st_atend_enviado` | integer | YES |
| `co_unico_ad_cidadao` | bigint | YES |
| `co_classificacao_risco` | bigint | YES |
| `co_unico_atend_prof` | character varying | YES |
| `tp_atend` | bigint | YES |
| `nu_conselho_classe` | character varying | YES |
| `co_uf_emissora_conselho_classe` | bigint | YES |
| `co_conselho_classe` | bigint | YES |
| `ds_versao_ficha` | character varying | YES |
| `co_racionalidade_saude` | bigint | YES |
| `co_lotacao_atend_compartilhado` | bigint | YES |
| `st_registro_historico` | integer | YES |
| `nu_revisao` | integer | YES |
| `st_cancelado` | integer | YES |
| `co_estagio` | bigint | YES |
| `co_marcador_consumo_alim` | bigint | YES |
| `tp_participacao_cidadao` | bigint | YES |
| `tp_participacao_prof_convidado` | bigint | YES |
| `co_assinatura_eletronica_atend` | bigint | YES |

## `tb_atend_prof_ad`  (~0 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_atend_prof_ad` | bigint | NO |
| `st_elegivel` | integer | YES |
| `co_ad_origem` | bigint | YES |
| `co_ad_modalidade` | bigint | YES |
| `co_ad_destino` | bigint | YES |
| `co_ad_tipo_elegivel` | bigint | YES |
| `nu_serial_aplicativo` | character varying | YES |
| `ds_fabricante_dispositivo` | character varying | YES |
| `ds_modelo_dispositivo` | character varying | YES |
| `co_cid10_principal` | bigint | YES |
| `co_cid10_secundario_1` | bigint | YES |
| `co_cid10_secundario_2` | bigint | YES |
| `nu_cns_cuidador` | character varying | YES |
| `no_cuidador` | character varying | YES |
| `tp_cds_cuidador` | bigint | YES |
| `dt_nascimento_cuidador` | date | YES |
| `nu_cpf_cuidador` | character varying | YES |

## `tb_atend_prof_ad_qst`  (~0 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_atend_prof_ad_qst` | bigint | NO |
| `ds_atend_prof_ad_qst` | character varying | YES |
| `st_atend_prof_ad_qst` | integer | YES |
| `nu_ordem` | integer | YES |
| `co_atend_prof_ad` | bigint | YES |
| `co_situacao_presente` | bigint | YES |

## `tb_atend_prof_obs`  (~21 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_atend_prof_obs` | bigint | NO |
| `co_atend_obs` | bigint | NO |

## `tb_atend_prof_odonto`  (~10,843 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_atend_prof_odonto` | bigint | NO |
| `tp_consulta_odonto` | bigint | YES |
| `ds_observacao_rpc` | character varying | YES |

## `tb_atend_prof_pre_natal`  (~4,236 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_atend_prof_pre_natal` | bigint | NO |
| `co_unico_pre_natal` | bigint | YES |
| `tp_edema` | bigint | YES |
| `st_gravidez_planejada` | integer | YES |
| `st_movimentacao_fetal` | integer | YES |

## `tb_atend_prof_puericultura`  (~1,203 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_atend_prof_puericultura` | bigint | NO |
| `tp_aleitamento_materno` | bigint | YES |

## `tb_atend_prof_tipo_encam_intrn`  (~0 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_atend_prof_tipo_enc_int` | bigint | NO |
| `co_agendado` | bigint | YES |
| `co_atend` | bigint | YES |
| `co_lotacao` | bigint | YES |
| `tp_encam_interno` | bigint | NO |
| `st_agendado` | integer | YES |

## `tb_cds_adm_medicamento`  (~6 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_adm_medicamento` | bigint | NO |
| `no_cds_adm_medicamento` | character varying | YES |

## `tb_cds_aleitamento_materno`  (~4 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_aleitamento_materno` | bigint | NO |
| `no_cds_aleitamento_materno` | character varying | YES |

## `tb_cds_atend_domiciliar`  (~102 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cds_atend_domiciliar` | bigint | NO |
| `co_cds_ficha_atend_domiciliar` | bigint | YES |
| `co_cds_turno` | bigint | YES |
| `nu_cartao_sus` | character varying | YES |
| `dt_nascimento` | timestamp with time zone | YES |
| `co_sexo` | bigint | YES |
| `co_local_atend` | bigint | YES |
| `co_ad_modalidade` | bigint | YES |
| `tp_atend_v20` | bigint | YES |
| `co_cid10` | bigint | YES |
| `co_ciap` | bigint | YES |
| `co_ad_destino_v20` | bigint | YES |
| `st_inicio_acompanhamento_obito` | integer | YES |
| `co_ad_destino` | bigint | YES |
| `tp_atend` | bigint | YES |
| `nu_cpf_cidadao` | character varying | YES |

## `tb_cds_atend_individual`  (~140,453 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cds_atend_individual` | bigint | NO |
| `co_cds_ficha_atend_individual` | bigint | NO |
| `co_prontuario` | bigint | YES |
| `nu_cartao_sus` | character varying | YES |
| `nu_prontuario` | character varying | YES |
| `dt_nascimento` | timestamp without time zone | NO |
| `co_local_atend` | bigint | YES |
| `co_cds_aleitamento_materno` | bigint | YES |
| `dt_ultima_menstruacao` | timestamp without time zone | YES |
| `co_cds_pic` | bigint | YES |
| `co_cid10` | bigint | YES |
| `st_ficou_observacao` | integer | YES |
| `st_vacina_em_dia` | integer | YES |
| `nu_idade_gestacional` | integer | YES |
| `co_ad_modalidade` | bigint | YES |
| `nu_peso` | double precision | YES |
| `nu_altura` | double precision | YES |
| `co_sexo` | bigint | YES |
| `tp_atend` | bigint | YES |
| `co_cds_turno` | bigint | YES |
| `st_gravidez_planejada` | integer | YES |
| `qt_gestacao_previa` | integer | YES |
| `qt_parto` | integer | YES |
| `co_racionalidade_saude` | bigint | YES |
| `nu_perimetro_cefalico` | numeric | YES |
| `co_cid10_2` | bigint | YES |
| `nu_cpf_cidadao` | character varying | YES |
| `st_nasf` | integer | NO |

## `tb_cds_atend_odonto`  (~26,318 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cds_atend_odonto` | bigint | NO |
| `co_cds_ficha_atend_odonto` | bigint | NO |
| `nu_cartao_sus` | character varying | YES |
| `nu_prontuario` | character varying | YES |
| `dt_nascimento` | timestamp without time zone | NO |
| `co_local_atend` | bigint | YES |
| `st_gestante` | integer | YES |
| `st_necessidade_especial` | integer | YES |
| `co_sexo` | bigint | YES |
| `tp_atend` | bigint | YES |
| `co_cds_turno` | bigint | YES |
| `nu_cpf_cidadao` | character varying | YES |
| `st_nasf` | integer | NO |

## `tb_cds_ativ_col_participante`  (~45,097 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cds_ativ_col_participnt` | bigint | NO |
| `co_cds_ficha_ativ_col` | bigint | NO |
| `nu_cartao_sus` | character varying | YES |
| `dt_nascimento` | timestamp without time zone | YES |
| `st_avaliacao_alterada` | integer | YES |
| `st_cessou_habito_fumar` | integer | YES |
| `st_abandonou_grupo` | integer | YES |
| `nu_peso` | double precision | YES |
| `nu_altura` | double precision | YES |
| `co_sexo` | bigint | YES |
| `nu_cpf_cidadao` | character varying | YES |

## `tb_cds_ativ_col_pratica`  (~32 linhas)
| coluna | tipo | null |
|---|---|---|
| `no_cds_ativ_col_pratica` | character varying | NO |
| `co_cds_ativ_col_pratica` | bigint | NO |
| `no_identificador` | character varying | NO |

## `tb_cds_ativ_col_publico_alvo`  (~18 linhas)
| coluna | tipo | null |
|---|---|---|
| `no_cds_ativ_col_publico_alvo` | character varying | NO |
| `co_cds_ativ_col_publico_alvo` | bigint | NO |
| `no_identificador` | character varying | NO |

## `tb_cds_ativ_col_tema`  (~7 linhas)
| coluna | tipo | null |
|---|---|---|
| `no_cds_ativ_col_tema` | character varying | NO |
| `co_cds_ativ_col_tema` | bigint | NO |
| `no_identificador` | character varying | NO |

## `tb_cds_aval_elegibilidade`  (~0 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cds_aval_elegibilidade` | bigint | NO |
| `co_cds_prof_cadastrante` | bigint | YES |
| `co_ad_modalidade` | bigint | YES |
| `co_ad_origem` | bigint | YES |
| `tp_ad_elegivel` | bigint | YES |
| `co_cid10_principal` | bigint | YES |
| `co_cid10_segundo` | bigint | YES |
| `co_cid10_terceiro` | bigint | YES |
| `co_localidade_cidadao` | bigint | YES |
| `co_localidade_cidadao_nasc` | bigint | YES |
| `co_localidade_origem` | bigint | YES |
| `co_nacionalidade` | bigint | YES |
| `co_raca_cor` | bigint | YES |
| `co_sexo` | bigint | YES |
| `tp_logradouro` | bigint | YES |
| `co_uf` | bigint | YES |
| `co_unico_ficha` | character varying | YES |
| `ds_complemento` | character varying | YES |
| `ds_email_cidadao` | character varying | YES |
| `dt_aval_elegibilidade` | timestamp with time zone | YES |
| `dt_nascimento` | timestamp with time zone | YES |
| `no_bairro` | character varying | YES |
| `no_cidadao` | character varying | YES |
| `no_logradouro` | character varying | YES |
| `no_mae_cidadao` | character varying | YES |
| `no_social_cidadao` | character varying | YES |
| `nu_cep` | character varying | YES |
| `nu_cns_cidadao` | character varying | YES |
| `nu_domicilio` | character varying | YES |
| `nu_fone_referencia` | character varying | YES |
| `nu_fone_residencia` | character varying | YES |
| `nu_nis_pis_pasep` | character varying | YES |
| `nu_prontuario` | character varying | YES |
| `st_desconhece_nome_mae` | integer | YES |
| `st_ficha` | integer | YES |
| `st_sem_numero` | integer | YES |
| `tp_cds_origem` | bigint | YES |
| `tp_cds_cuidador` | bigint | YES |
| `ds_versao_ficha` | character varying | YES |
| `co_cds_turno` | bigint | YES |
| `co_pais` | bigint | YES |
| `co_etnia` | bigint | YES |
| `no_pai_cidadao` | character varying | YES |
| `st_desconhece_nome_pai` | integer | YES |
| `dt_naturalizacao` | timestamp with time zone | YES |
| `ds_portaria_naturalizacao` | character varying | YES |
| `dt_entrada_brasil` | timestamp with time zone | YES |
| `nu_cns_cuidador` | character varying | YES |
| `co_cds_prof_at_compartilhado` | bigint | YES |
| `ds_ponto_referencia` | character varying | YES |
| `co_ad_procedencia` | bigint | YES |
| `nu_cpf_cidadao` | character varying | YES |
| `nu_cpf_cuidador` | character varying | YES |

## `tb_cds_cad_domiciliar`  (~42,193 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cds_cad_domiciliar` | bigint | NO |
| `tp_logradouro` | bigint | YES |
| `no_logradouro` | character varying | YES |
| `nu_domicilio` | character varying | YES |
| `ds_complemento` | character varying | YES |
| `no_bairro` | character varying | YES |
| `co_municipio` | bigint | YES |
| `nu_cep` | character varying | YES |
| `nu_fone_residencia` | character varying | YES |
| `nu_fone_referencia` | character varying | YES |
| `ds_rg_recusa_cad` | character varying | YES |
| `dt_cad_domiciliar` | timestamp without time zone | YES |
| `st_ficha` | integer | YES |
| `tp_cds_origem` | bigint | YES |
| `co_unico_ficha` | character varying | NO |
| `st_recusa_cad` | integer | YES |
| `co_localidade_origem` | bigint | YES |
| `co_uf` | bigint | YES |
| `no_logradouro_filtro` | character varying | YES |
| `st_atualizacao` | integer | YES |
| `co_cds_prof_cadastrante` | bigint | NO |
| `co_unico_domicilio` | character varying | YES |
| `st_sem_numero` | integer | YES |
| `st_versao_atual` | integer | YES |
| `ds_versao_ficha` | character varying | YES |
| `ds_ponto_referencia` | character varying | YES |
| `no_instituicao_permanencia` | character varying | YES |
| `st_outros_prof_vinculados` | integer | YES |
| `no_responsavel_tecnico` | character varying | YES |
| `nu_cns_responsavel_tecnico` | character varying | YES |
| `no_cargo_instituicao` | character varying | YES |
| `nu_fone_responsavel_tecnico` | character varying | YES |
| `tp_cds_imovel` | bigint | YES |
| `nu_micro_area` | character varying | YES |
| `st_fora_area` | integer | YES |
| `ds_complemento_filtro` | character varying | YES |
| `st_gerado_automaticamente` | integer | YES |
| `nu_latitude` | double precision | YES |
| `nu_longitude` | double precision | YES |
| `co_tipo_endereco` | bigint | YES |
| `co_dsei` | bigint | YES |
| `co_polo_base` | bigint | YES |
| `co_aldeia` | bigint | YES |
| `co_localidade_aldeia` | bigint | YES |
| `co_uf_aldeia` | bigint | YES |
| `nu_residencia_indigena` | character varying | YES |
| `st_microarea_polo_base` | integer | YES |

## `tb_cds_cad_individual`  (~142,335 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_pais` | bigint | YES |
| `co_municipio` | bigint | YES |
| `nu_pis_pasep` | character varying | YES |
| `nu_cartao_sus_responsavel` | character varying | YES |
| `dt_nascimento_responsavel` | timestamp without time zone | YES |
| `ds_rg_recusa_cad` | character varying | YES |
| `co_unidade_saude` | bigint | YES |
| `dt_cad_individual` | timestamp without time zone | YES |
| `st_ficha` | integer | YES |
| `tp_cds_origem` | bigint | YES |
| `co_cbo` | bigint | YES |
| `co_unico_ficha` | character varying | NO |
| `st_recusa_cad` | integer | YES |
| `st_responsavel_familiar` | integer | YES |
| `co_seq_cds_cad_individual` | bigint | NO |
| `co_localidade_origem` | bigint | YES |
| `nu_cns_cidadao` | character varying | YES |
| `no_cidadao` | character varying | YES |
| `no_social_cidadao` | character varying | YES |
| `dt_nascimento` | timestamp without time zone | YES |
| `co_raca_cor` | bigint | YES |
| `co_sexo` | bigint | YES |
| `no_mae_cidadao` | character varying | YES |
| `st_desconhece_nome_mae` | integer | YES |
| `co_nacionalidade` | bigint | YES |
| `nu_celular_cidadao` | character varying | YES |
| `st_atualizacao` | integer | YES |
| `ds_email_cidadao` | character varying | YES |
| `co_cds_prof_cadastrante` | bigint | NO |
| `co_unico_ficha_origem` | character varying | YES |
| `st_versao_atual` | integer | YES |
| `co_unico_grupo` | character varying | YES |
| `no_cidadao_filtro` | character varying | YES |
| `ds_versao_ficha` | character varying | YES |
| `co_etnia` | bigint | YES |
| `no_pai_cidadao` | character varying | YES |
| `st_desconhece_nome_pai` | integer | YES |
| `dt_naturalizacao` | timestamp with time zone | YES |
| `ds_portaria_naturalizacao` | character varying | YES |
| `dt_entrada_brasil` | timestamp with time zone | YES |
| `dt_obito` | timestamp with time zone | YES |
| `nu_declaracao_obito` | character varying | YES |
| `nu_micro_area` | character varying | YES |
| `st_fora_area` | integer | YES |
| `st_ficha_inativa` | integer | YES |
| `st_gerado_automaticamente` | integer | YES |
| `nu_cpf_cidadao` | character varying | YES |
| `nu_cpf_responsavel` | character varying | YES |
| `st_erro_inativacao` | integer | YES |

## `tb_cds_cidadao_resposta`  (~3,790,152 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cds_cidadao_resposta` | bigint | NO |
| `co_pergunta` | bigint | NO |
| `co_pergunta_detalhe` | bigint | YES |
| `ds_resposta` | character varying | YES |
| `st_resposta` | integer | YES |
| `co_cds_cad_individual` | bigint | YES |

## `tb_cds_domicilio`  (~9,981 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cds_domicilio` | bigint | NO |
| `tp_logradouro` | bigint | YES |
| `ds_complemento` | character varying | YES |
| `co_municipio` | bigint | YES |
| `no_logradouro` | character varying | YES |
| `no_bairro` | character varying | YES |
| `ds_cep` | character varying | YES |
| `nu_fone_referencia` | character varying | YES |
| `nu_fone_residencia` | character varying | YES |
| `nu_domicilio` | character varying | YES |
| `co_unico_domicilio` | character varying | YES |
| `dt_ultima_atualizacao` | timestamp with time zone | YES |
| `qt_referencia` | bigint | YES |
| `st_sem_numero` | integer | YES |
| `co_uf` | bigint | YES |
| `nu_ine` | character varying | YES |
| `nu_cnes` | character varying | YES |
| `co_unico_ultima_ficha` | character varying | YES |
| `nu_micro_area` | character varying | YES |
| `st_fora_area` | integer | YES |
| `tp_cds_imovel` | bigint | YES |
| `ds_ponto_referencia` | character varying | YES |
| `no_instituicao_permanencia` | character varying | YES |
| `st_outros_prof_vinculados` | integer | YES |
| `no_responsavel_tecnico` | character varying | YES |
| `nu_cns_responsavel_tecnico` | character varying | YES |
| `no_cargo_instituicao` | character varying | YES |
| `nu_contato_responsavel_tecnico` | character varying | YES |
| `nu_latitude` | double precision | YES |
| `nu_longitude` | double precision | YES |
| `no_bairro_filtro` | character varying | YES |
| `no_logradouro_filtro` | character varying | YES |
| `st_cadastro_completo` | integer | YES |
| `dt_ultima_visita` | date | YES |
| `nu_cns` | character varying | YES |
| `nu_cbo_2002` | character varying | YES |
| `co_tipo_abstcmento_agua` | bigint | YES |
| `co_tipo_acesso_dom` | bigint | YES |
| `co_tipo_destino_lixo` | bigint | YES |
| `co_tipo_domicilio` | bigint | YES |
| `co_tipo_escmento_sntar` | bigint | YES |
| `co_tipo_localizacao` | bigint | YES |
| `co_tipo_material_parede` | bigint | YES |
| `co_tipo_posse_terra` | bigint | YES |
| `co_tipo_situacao_moradia` | bigint | YES |
| `co_tipo_tratamento_agua` | bigint | YES |
| `st_energia_eletrica` | integer | YES |
| `nu_comodos` | integer | YES |
| `nu_moradores` | integer | YES |
| `co_tipo_origem_energia_eletric` | bigint | YES |
| `co_tipo_endereco` | bigint | YES |
| `co_dsei` | bigint | YES |
| `co_polo_base` | bigint | YES |
| `co_aldeia` | bigint | YES |
| `co_localidade_aldeia` | bigint | YES |
| `co_uf_aldeia` | bigint | YES |
| `nu_residencia_indigena` | character varying | YES |
| `st_microarea_polo_base` | integer | YES |
| `st_status_recusa` | integer | YES |
| `st_ativo` | integer | NO |
| `st_possui_inconsistencia` | integer | YES |

## `tb_cds_domicilio_familia`  (~38,694 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cds_domicilio_familia` | bigint | NO |
| `co_cds_cad_domiciliar` | bigint | NO |
| `nu_prontuario` | character varying | YES |
| `nu_cartao_sus` | character varying | YES |
| `dt_nascimento` | timestamp without time zone | YES |
| `co_renda_familiar` | bigint | YES |
| `dt_mudanca` | timestamp without time zone | YES |
| `qt_membros_familia` | integer | YES |
| `st_mudanca` | integer | YES |
| `nu_cpf_cidadao` | character varying | YES |

## `tb_cds_domicilio_resposta`  (~534,888 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cds_domicilio_resposta` | bigint | NO |
| `co_cds_cad_domiciliar` | bigint | NO |
| `co_pergunta` | bigint | NO |
| `co_pergunta_detalhe` | bigint | YES |
| `ds_resposta` | character varying | YES |
| `st_resposta` | integer | YES |

## `tb_cds_ficha_atend_domiciliar`  (~5 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cds_ficha_atend_dom` | bigint | NO |
| `dt_ficha` | timestamp with time zone | YES |
| `st_ficha` | integer | YES |
| `tp_cds_origem` | bigint | YES |
| `co_unico_ficha` | character varying | NO |
| `co_cds_prof_principal` | bigint | YES |
| `co_localidade_origem` | bigint | YES |
| `ds_versao_ficha` | character varying | YES |
| `co_cds_prof_atend_comp` | bigint | YES |

## `tb_cds_ficha_atend_individual`  (~25,805 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cds_ficha_atend_indivdl` | bigint | NO |
| `dt_ficha` | timestamp without time zone | YES |
| `st_ficha` | integer | YES |
| `tp_cds_origem` | bigint | YES |
| `co_unico_ficha` | character varying | NO |
| `co_cds_prof` | bigint | NO |
| `co_localidade_origem` | bigint | YES |
| `ds_versao_ficha` | character varying | YES |

## `tb_cds_ficha_atend_odonto`  (~3,515 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cds_ficha_atend_odonto` | bigint | NO |
| `dt_ficha` | timestamp without time zone | YES |
| `st_ficha` | integer | YES |
| `tp_cds_origem` | bigint | YES |
| `co_unico_ficha` | character varying | NO |
| `co_cds_prof` | bigint | NO |
| `co_localidade_origem` | bigint | YES |
| `ds_versao_ficha` | character varying | YES |

## `tb_cds_ficha_ativ_col`  (~7,263 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cds_ficha_ativ_col` | bigint | NO |
| `dt_ativ_col` | timestamp without time zone | YES |
| `hr_inicio` | timestamp without time zone | YES |
| `hr_fim` | timestamp without time zone | YES |
| `co_inep_escola` | bigint | YES |
| `ds_local_ativ` | character varying | YES |
| `st_ficha` | integer | YES |
| `tp_cds_origem` | bigint | YES |
| `co_unico_ficha` | character varying | NO |
| `qt_avaliacao_alterada` | integer | YES |
| `qt_participante_ativ` | integer | YES |
| `qt_participante_programado` | integer | YES |
| `tp_cds_ativ_col` | bigint | YES |
| `co_cds_prof_responsavel` | bigint | NO |
| `co_localidade_origem` | bigint | YES |
| `ds_versao_ficha` | character varying | YES |
| `co_cds_turno` | bigint | YES |
| `nu_cnes` | character varying | YES |
| `co_proced_sigtap` | bigint | YES |
| `st_pse_educacao` | integer | YES |
| `st_pse_saude` | integer | YES |

## `tb_cds_ficha_consumo_alimentar`  (~47,488 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cds_ficha_consumo_alim` | bigint | NO |
| `co_cds_prof` | bigint | YES |
| `co_localidade_origem` | bigint | YES |
| `dt_ficha` | timestamp with time zone | YES |
| `nu_cns_cidadao` | character varying | YES |
| `no_identificacao_cidadao` | character varying | YES |
| `dt_nascimento_cidadao` | timestamp with time zone | YES |
| `co_sexo` | bigint | YES |
| `co_local_atend` | bigint | YES |
| `co_qst_questionario_respondido` | bigint | YES |
| `st_ficha` | integer | YES |
| `co_unico_ficha` | character varying | NO |
| `tp_cds_origem` | bigint | YES |
| `ds_versao_ficha` | character varying | YES |
| `nu_cpf_cidadao` | character varying | YES |

## `tb_cds_ficha_proced`  (~20,975 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cds_ficha_proced` | bigint | NO |
| `dt_ficha` | timestamp without time zone | YES |
| `qt_afericao_pressao_arterial` | bigint | YES |
| `qt_glicemia` | bigint | YES |
| `qt_afericao_temperatura` | bigint | YES |
| `qt_medicao_altura` | bigint | YES |
| `qt_curativo_simples` | bigint | YES |
| `qt_medicao_peso` | bigint | YES |
| `qt_coleta_material` | bigint | YES |
| `st_ficha` | integer | YES |
| `tp_cds_origem` | bigint | YES |
| `co_unico_ficha` | character varying | NO |
| `co_cds_prof` | bigint | NO |
| `co_localidade_origem` | bigint | YES |
| `ds_versao_ficha` | character varying | YES |

## `tb_cds_ficha_vacinacao`  (~2,238 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cds_ficha_vacinacao` | bigint | NO |
| `co_unico_ficha` | character varying | NO |
| `dt_ficha` | timestamp with time zone | YES |
| `st_ficha` | integer | YES |
| `tp_cds_origem` | bigint | YES |
| `co_cds_prof` | bigint | YES |
| `co_localidade_origem` | bigint | YES |
| `ds_versao_ficha` | character varying | YES |
| `st_cancelado` | integer | YES |
| `nu_revisao` | integer | YES |
| `co_unico_ficha_cancelada` | character varying | YES |

## `tb_cds_ficha_visita_domiciliar`  (~732,155 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cds_ficha_visita_dom` | bigint | NO |
| `dt_ficha` | timestamp without time zone | YES |
| `st_ficha` | integer | YES |
| `tp_cds_origem` | bigint | YES |
| `co_unico_ficha` | character varying | NO |
| `co_cds_prof` | bigint | NO |
| `co_localidade_origem` | bigint | YES |
| `ds_versao_ficha` | character varying | YES |

## `tb_cds_ficha_zika_microcefalia`  (~0 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cds_ficha_zica_micrcfl` | bigint | NO |
| `co_cds_turno` | bigint | YES |
| `co_cds_prof` | bigint | YES |
| `nu_cns_cidadao` | character varying | YES |
| `nu_cns_responsavel_familiar` | character varying | YES |
| `dt_ficha_complementar` | timestamp with time zone | YES |
| `st_ficha` | integer | YES |
| `st_enfileirado` | integer | YES |
| `tp_cds_origem` | bigint | YES |
| `co_unico_ficha` | character varying | NO |
| `co_localidade_origem` | bigint | YES |
| `dt_teste_olhinho` | timestamp with time zone | YES |
| `co_teste_olhinho` | bigint | YES |
| `dt_exame_fundo_olho` | timestamp with time zone | YES |
| `co_exame_fundo_olho` | bigint | YES |
| `dt_exame_orelhinha` | timestamp with time zone | YES |
| `co_exame_orelhinha` | bigint | YES |
| `dt_us_transfontanela` | timestamp with time zone | YES |
| `co_us_transfontanela` | bigint | YES |
| `dt_tomografia_computadorizada` | timestamp with time zone | YES |
| `co_tomografia_computadorizada` | bigint | YES |
| `dt_ressonancia_magnetica` | timestamp with time zone | YES |
| `co_ressonancia_magnetica` | bigint | YES |
| `ds_versao_ficha` | character varying | YES |
| `nu_cpf_cidadao` | character varying | YES |
| `nu_cpf_responsavel` | character varying | YES |

## `tb_cds_pic`  (~8 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_pic` | bigint | NO |
| `no_cds_pic` | character varying | NO |
| `no_cds_pic_filtro` | character varying | NO |

## `tb_cds_proced`  (~164,011 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cds_proced` | bigint | NO |
| `co_cds_ficha_proced` | bigint | NO |
| `nu_cartao_sus` | character varying | YES |
| `nu_prontuario` | character varying | YES |
| `dt_nascimento` | timestamp without time zone | NO |
| `co_local_atend` | bigint | YES |
| `st_escuta_inicial` | integer | YES |
| `co_sexo` | bigint | YES |
| `co_cds_turno` | bigint | YES |
| `nu_cpf_cidadao` | character varying | YES |

## `tb_cds_prof`  (~1,255 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cds_prof` | bigint | NO |
| `nu_cns` | character varying | YES |
| `nu_ine` | character varying | YES |
| `nu_cbo_2002` | character varying | YES |
| `nu_cnes` | character varying | YES |
| `co_unico_cds_prof` | character varying | NO |

## `tb_cds_tipo_atend_nasf`  (~3 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_tipo_atend_nasf` | bigint | NO |
| `no_cds_tipo_atend_nasf` | character varying | NO |
| `no_identificador` | character varying | NO |

## `tb_cds_tipo_ativ_col`  (~7 linhas)
| coluna | tipo | null |
|---|---|---|
| `no_cds_tipo_ativ_col` | character varying | NO |
| `co_cds_tipo_ativ_col` | bigint | NO |
| `no_identificador` | character varying | NO |

## `tb_cds_tipo_conduta`  (~14 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_tipo_conduta` | bigint | NO |
| `no_cds_tipo_conduta` | character varying | NO |
| `no_identificador` | character varying | NO |

## `tb_cds_tipo_cuidador`  (~8 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_tipo_cuidador` | bigint | NO |
| `no_cds_tipo_cuidador` | character varying | NO |
| `no_identificador` | character varying | NO |

## `tb_cds_tipo_imovel`  (~14 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_tipo_imovel` | bigint | NO |
| `no_cds_tipo_imovel` | character varying | YES |
| `no_identificador` | character varying | YES |

## `tb_cds_tipo_origem`  (~7 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_tipo_origem` | bigint | NO |
| `no_cds_tipo_origem` | character varying | NO |
| `no_identificador` | character varying | NO |

## `tb_cds_tipo_situacao_presente`  (~24 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_tipo_situacao_presente` | bigint | NO |
| `no_cds_tipo_situacao_presente` | character varying | NO |
| `no_identificador` | character varying | NO |

## `tb_cds_tipo_vig_saude_bucal`  (~7 linhas)
| coluna | tipo | null |
|---|---|---|
| `no_cds_tipo_vig_saude_bucal` | character varying | NO |
| `co_cds_tipo_vig_saude_bucal` | bigint | NO |
| `no_identificador` | character varying | NO |

## `tb_cds_turno`  (~3 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_turno` | bigint | NO |
| `no_cds_turno` | character varying | NO |
| `no_identificador` | character varying | NO |

## `tb_cds_vacina`  (~39,950 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cds_vacina` | bigint | NO |
| `co_estrategia_vacinacao` | bigint | YES |
| `co_imunobiologico` | bigint | YES |
| `co_dose_imunobiologico` | bigint | YES |
| `ds_lote` | character varying | YES |
| `ds_lote_filtro` | character varying | YES |
| `no_fabricante` | character varying | YES |
| `no_fabricante_filtro` | character varying | YES |
| `co_cds_vacinacao` | bigint | YES |
| `co_grupo_atendimento` | bigint | YES |
| `co_cbo_prescritor` | bigint | YES |
| `co_cid10_motivo_indicacao` | bigint | YES |
| `st_pesquisa_clinica` | integer | YES |
| `ds_anvisa_protocolo_estudo` | character varying | YES |
| `ds_anvisa_protocolo_versao` | character varying | YES |
| `ds_anvisa_numero_registro` | character varying | YES |
| `co_via_adm_vacina` | bigint | YES |
| `co_local_apl_vacina` | bigint | YES |

## `tb_cds_vacinacao`  (~21,281 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cds_vacinacao` | bigint | NO |
| `co_cds_turno` | bigint | YES |
| `nu_prontuario` | character varying | YES |
| `nu_cartao_sus` | character varying | YES |
| `dt_nascimento` | timestamp with time zone | YES |
| `co_sexo` | bigint | YES |
| `co_local_atend` | bigint | YES |
| `st_viajante` | integer | YES |
| `st_comunicante_hanseniase` | integer | YES |
| `co_cds_ficha_vacinacao` | bigint | YES |
| `nu_cpf_cidadao` | character varying | YES |
| `co_condicao_maternal` | bigint | YES |

## `tb_cds_visita_dom_desfecho`  (~3 linhas)
| coluna | tipo | null |
|---|---|---|
| `no_cds_visita_dom_desfecho` | character varying | NO |
| `co_cds_visita_dom_desfecho` | bigint | NO |
| `no_identificador` | character varying | NO |

## `tb_cds_visita_dom_motivo`  (~38 linhas)
| coluna | tipo | null |
|---|---|---|
| `no_cds_visita_dom_motivo` | character varying | NO |
| `co_cds_visita_dom_motivo` | bigint | NO |
| `no_identificador` | character varying | NO |

## `tb_cds_visita_domiciliar`  (~1,247,973 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cds_visita_domiciliar` | bigint | NO |
| `co_cds_ficha_visita_domiciliar` | bigint | NO |
| `nu_cartao_sus` | character varying | YES |
| `nu_prontuario` | character varying | YES |
| `dt_nascimento` | timestamp without time zone | YES |
| `st_acompanhada_outro_prof` | integer | YES |
| `co_cds_turno` | bigint | YES |
| `co_sexo` | bigint | YES |
| `co_cds_visita_dom_desfecho` | bigint | YES |
| `tp_cds_imovel` | bigint | YES |
| `nu_micro_area` | character varying | YES |
| `st_fora_area` | integer | YES |
| `nu_peso` | numeric | YES |
| `nu_altura` | numeric | YES |
| `nu_cpf_cidadao` | character varying | YES |
| `tp_glicemia` | integer | YES |
| `nu_medicao_pressao_arterial` | character varying | YES |
| `nu_medicao_temperatura` | character varying | YES |
| `nu_medicao_glicemia` | character varying | YES |
| `nu_latitude` | double precision | YES |
| `nu_longitude` | double precision | YES |
| `co_uuid_origem_fcd` | character varying | YES |

## `tb_ciap`  (~750 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_ciap` | bigint | NO |
| `co_ciap` | character varying | YES |
| `ds_ciap` | character varying | YES |
| `ds_ciap_filtro` | character varying | NO |
| `st_filtro_padrao` | integer | YES |
| `co_cid10_encaminhamento` | bigint | YES |
| `no_sexo` | character varying | YES |

## `tb_ciap_capitulo`  (~18 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_ciap_capitulo` | bigint | NO |
| `co_capitulo` | character varying | YES |
| `ds_capitulo` | character varying | YES |

## `tb_ciap_componente`  (~7 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_ciap_componente` | bigint | NO |
| `no_ciap_componente` | character varying | YES |

## `tb_ciap_dab`  (~24 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_ciap` | bigint | NO |
| `nu_ciap_ms` | character varying | YES |

## `tb_ciap_ms`  (~726 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_ciap` | bigint | NO |
| `ds_inclusao` | character varying | YES |
| `ds_exclusao` | character varying | YES |
| `ds_criterio` | character varying | YES |
| `ds_nota` | character varying | YES |
| `ds_definicao` | character varying | YES |
| `co_ciap_componente` | bigint | YES |
| `tp_ciap` | bigint | YES |
| `co_ciap_capitulo` | bigint | YES |
| `ds_inclusao_filtro` | character varying | YES |

## `tb_cid10`  (~14,240 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cid10` | bigint | NO |
| `nu_cid10` | character varying | NO |
| `tp_agravo` | bigint | NO |
| `no_cid10` | character varying | NO |
| `no_cid10_filtro` | character varying | NO |
| `st_ativo` | integer | NO |
| `no_sexo` | character varying | YES |
| `nu_cid10_filtro` | character varying | YES |

## `tb_cidadao`  (~46,742 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cidadao` | bigint | NO |
| `st_desconhece_nome_mae` | integer | NO |
| `co_localidade` | bigint | YES |
| `nu_area` | character varying | YES |
| `nu_micro_area` | character varying | YES |
| `nu_nis_pis_pasep` | character varying | YES |
| `dt_atualizado` | timestamp without time zone | YES |
| `nu_cns_responsavel` | character varying | YES |
| `no_responsavel` | character varying | YES |
| `dt_nascimento_responsavel` | timestamp without time zone | YES |
| `nu_cns_cuidador` | character varying | YES |
| `no_cuidador` | character varying | YES |
| `dt_nascimento_cuidador` | timestamp without time zone | YES |
| `tp_cds_cuidador` | bigint | YES |
| `co_unico_cidadao` | character varying | NO |
| `co_nacionalidade` | bigint | NO |
| `co_pais_nascimento` | bigint | YES |
| `co_unico_ultima_ficha` | character varying | YES |
| `dt_ultima_ficha` | date | YES |
| `st_registro_cadsus` | integer | YES |
| `dt_atualizado_cadsus` | date | YES |
| `st_desconhece_nome_pai` | integer | YES |
| `dt_naturalizacao` | timestamp with time zone | YES |
| `dt_entrada_brasil` | timestamp with time zone | YES |
| `nu_portaria_naturalizacao` | character varying | YES |
| `st_fora_area` | integer | YES |
| `st_infrm_orientacao_sexual` | integer | YES |
| `tp_orientacao_sexual` | character varying | YES |
| `st_infrm_identidade_genero` | integer | YES |
| `tp_identidade_genero` | character varying | YES |
| `st_compartilhamento_prontuario` | integer | YES |
| `st_ativo` | integer | YES |
| `st_nao_possui_cuidador` | integer | YES |
| `nu_cpf` | character varying | YES |
| `nu_cns` | character varying | YES |
| `no_cidadao` | character varying | YES |
| `no_cidadao_filtro` | character varying | YES |
| `co_escolaridade` | bigint | YES |
| `co_raca_cor` | bigint | YES |
| `co_etnia` | bigint | YES |
| `co_estado_civil` | bigint | YES |
| `co_cbo` | bigint | YES |
| `dt_nascimento` | date | YES |
| `dt_obito` | date | YES |
| `no_mae` | character varying | YES |
| `no_mae_filtro` | character varying | YES |
| `no_pai` | character varying | YES |
| `no_social` | character varying | YES |
| `st_faleceu` | integer | YES |
| `nu_documento_obito` | character varying | YES |
| `st_dados_obito_cadsus` | integer | YES |
| `no_localidade_exterior` | character varying | YES |
| `co_pais_exterior` | bigint | YES |
| `ds_cep` | character varying | YES |
| `ds_complemento` | character varying | YES |
| `ds_ponto_referencia` | character varying | YES |
| `ds_logradouro` | character varying | YES |
| `co_uf` | bigint | YES |
| `co_localidade_endereco` | bigint | YES |
| `nu_numero` | character varying | YES |
| `st_sem_numero` | integer | YES |
| `no_bairro` | character varying | YES |
| `no_bairro_filtro` | character varying | YES |
| `tp_logradouro` | bigint | YES |
| `nu_telefone_residencial` | character varying | YES |
| `nu_telefone_celular` | character varying | YES |
| `nu_telefone_contato` | character varying | YES |
| `ds_email` | character varying | YES |
| `st_ativo_para_exibicao` | integer | YES |
| `st_unificado` | integer | NO |
| `st_territorio_utiliza_cpf` | integer | YES |
| `nu_cpf_cuidador` | character varying | YES |
| `nu_cpf_responsavel` | character varying | YES |
| `no_tipo_sanguineo` | character varying | YES |
| `no_sexo` | character varying | YES |
| `co_aldeia_residencia` | bigint | YES |
| `co_tipo_endereco` | bigint | YES |
| `co_polo_base_residencia` | bigint | YES |
| `co_dsei_residencia` | bigint | YES |
| `nu_familia` | character varying | YES |

## `tb_cidadao_aldeado`  (~0 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cidadao_aldeado` | bigint | NO |
| `co_cidadao` | bigint | NO |
| `co_aldeia_nascimento` | bigint | YES |
| `co_funcao_social` | bigint | YES |
| `co_local_ocorrencia` | bigint | YES |
| `no_tradicional` | character varying | YES |
| `no_responsavel_legal` | character varying | YES |
| `st_chefe_familia` | integer | NO |
| `co_uf_nascimento` | bigint | YES |
| `no_unidade_funai` | character varying | YES |
| `nu_livro` | integer | YES |
| `nu_folha` | integer | YES |
| `nu_cadastro_unico` | character varying | YES |
| `dt_emissao` | date | YES |
| `dt_reconhecimento` | date | NO |
| `dt_ausencia` | date | YES |
| `dt_retorno` | date | YES |

## `tb_cidadao_bolsa_familia`  (~82,079 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cidadao_bolsa_familia` | bigint | NO |
| `nu_documento` | character varying | NO |
| `tp_documento` | character varying | NO |
| `no_cidadao` | character varying | NO |
| `ds_vigencia` | character varying | NO |
| `co_importacao_bolsa_familia` | bigint | NO |
| `nu_posicao_arquivo` | bigint | YES |

## `tb_cidadao_grupo`  (~47,337 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cidadao_grupo` | bigint | NO |
| `nu_cns` | character varying | YES |
| `nu_uuid_ultima_ficha` | character varying | YES |
| `nu_uuid_origem` | character varying | YES |
| `co_cidadao` | bigint | NO |
| `co_cidadao_master` | bigint | NO |
| `co_cidadao_unificado` | bigint | NO |
| `dt_atualizacao` | timestamp with time zone | YES |
| `nu_cpf` | character varying | YES |

## `tb_cidadao_grupo_ativ_col`  (~0 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cidadao_grupo` | bigint | NO |
| `co_unico_cidadao_grupo` | character varying | NO |
| `no_cidadao_grupo` | character varying | YES |
| `nu_cns` | character varying | YES |
| `dt_nascimento` | date | YES |
| `co_sexo` | integer | YES |
| `nu_cpf` | character varying | YES |

## `tb_cidadao_nucleo_familiar`  (~69,880 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cidadao_nucleo_familiar` | bigint | NO |
| `dt_ultima_atualizacao` | date | NO |
| `nu_ine` | character varying | YES |
| `nu_cnes` | character varying | NO |
| `nu_cpf_cns_responsavel` | character varying | YES |
| `st_responsavel` | integer | NO |
| `st_mudou_se` | integer | NO |
| `co_cidadao` | bigint | NO |
| `nu_cns_profissional` | character varying | YES |
| `nu_cbo2002` | character varying | YES |
| `co_grau_parentesco` | integer | YES |

## `tb_cidadao_unificacao_base`  (~0 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cidadao_unificacao_base` | bigint | NO |
| `nu_cpf` | character varying | YES |
| `nu_cns` | character varying | YES |
| `st_documentos_cidadao` | integer | YES |
| `co_cidadao` | bigint | NO |
| `co_unificacao_base` | bigint | NO |

## `tb_cidadao_vinculacao_equipe`  (~44,233 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cidadao_vinculacao_eqp` | bigint | NO |
| `co_cidadao` | bigint | NO |
| `co_unico_ficha` | character varying | NO |
| `co_unico_cadastro_individual` | character varying | YES |
| `st_envio` | integer | NO |
| `ds_versao_ficha` | character varying | NO |
| `st_usar_cadastro_individual` | integer | YES |
| `st_saida_cadastro_obito` | integer | YES |
| `st_saida_cadastro_territorio` | integer | YES |
| `dt_atualizacao_cadastro` | timestamp with time zone | NO |
| `co_prof_cadastrante_cds` | bigint | YES |
| `co_atorpapel_cadastrante_pec` | bigint | YES |
| `tp_cds_origem` | bigint | YES |
| `nu_cnes` | character varying | YES |
| `nu_ine` | character varying | YES |

## `tb_equipe`  (~32 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_equipe` | bigint | NO |
| `nu_ine` | character varying | YES |
| `st_ativo` | integer | NO |
| `co_unidade_saude` | bigint | NO |
| `qt_referencia` | bigint | YES |
| `tp_equipe` | bigint | YES |
| `ds_area` | character varying | YES |
| `no_equipe` | character varying | YES |
| `no_equipe_filtro` | character varying | YES |
| `co_unico_equipe` | character varying | YES |

## `tb_equipe_unificacao_base`  (~0 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_equipe_unificacao_base` | bigint | NO |
| `nu_ine` | character varying | YES |
| `nu_cnes` | character varying | YES |
| `st_criado_unificacao` | integer | YES |
| `co_unificacao_base` | bigint | NO |

## `tb_pre_natal`  (~1,340 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_pre_natal` | bigint | NO |
| `co_problema` | bigint | YES |
| `co_prontuario` | bigint | YES |
| `tp_gravidez` | bigint | YES |
| `dt_ultima_menstruacao` | timestamp with time zone | YES |
| `dt_desfecho` | timestamp with time zone | YES |
| `st_gravidez_planejada` | integer | YES |
| `st_alto_risco` | integer | YES |
| `co_unico_pre_natal` | bigint | YES |

## `tb_proced`  (~5,265 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_proced` | bigint | NO |
| `no_proced` | character varying | NO |
| `no_proced_filtro` | character varying | NO |
| `nu_idade_minima` | integer | NO |
| `nu_idade_maxima` | integer | NO |
| `co_proced` | character varying | NO |
| `dt_competencia` | character varying | NO |
| `st_ativo` | integer | NO |
| `st_masculino` | integer | YES |
| `st_feminino` | integer | YES |
| `co_complexidade` | bigint | YES |
| `co_proced_grupo` | bigint | YES |
| `co_proced_subgrupo` | bigint | YES |
| `co_proced_forma_organizacional` | bigint | YES |
| `st_filtro_padrao` | integer | YES |
| `st_proced_padrao_dab` | integer | YES |
| `st_proced_dab` | integer | YES |
| `co_proced_filtro` | character varying | YES |
| `co_proced_ref_sigtap` | bigint | YES |
| `st_idade_aplicavel` | integer | NO |
| `tp_proced` | character varying | YES |
| `st_plano` | integer | YES |
| `st_exame` | integer | YES |
| `dt_ultima_atualizacao` | timestamp without time zone | NO |

## `tb_proced_automatico`  (~191 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_proced_automatico` | bigint | NO |
| `co_proced` | bigint | NO |
| `co_cbo` | bigint | NO |
| `st_consulta_agendada` | integer | YES |
| `st_atend_odonto` | integer | YES |

## `tb_proced_exame_especifico`  (~16 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_proced_exame_especifico` | bigint | NO |
| `no_proced_exame_especifico` | character varying | NO |
| `no_identificador` | character varying | NO |

## `tb_proced_filtro`  (~1,591 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_proced` | bigint | NO |
| `st_proced` | integer | NO |
| `st_proced_exame` | integer | NO |
| `st_proced_bucal` | integer | NO |

## `tb_proced_forma_organizacional`  (~414 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_proced_forma_organizacional` | bigint | NO |
| `co_proced_grupo` | bigint | NO |
| `co_proced_subgrupo` | bigint | NO |
| `no_proced_forma_organizacional` | character varying | NO |
| `dt_competencia` | character varying | NO |
| `nu_ms` | character varying | NO |

## `tb_proced_grupo`  (~9 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_proced_grupo` | bigint | NO |
| `no_proced_grupo` | character varying | NO |
| `dt_competencia` | character varying | NO |
| `nu_ms` | character varying | NO |

## `tb_proced_nome_popular`  (~0 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_proced_nome_popular` | bigint | NO |
| `co_proced` | bigint | YES |
| `no_popular` | character varying | YES |
| `no_sinonimos` | character varying | YES |

## `tb_proced_solicitado`  (~0 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_proced_solicitado` | bigint | NO |
| `co_prontuario` | bigint | NO |
| `co_proced` | bigint | NO |
| `ds_orientacao` | character varying | YES |
| `co_lotacao_solicitante` | bigint | NO |
| `dt_solicitacao` | timestamp without time zone | NO |
| `co_lotacao_executante` | bigint | YES |
| `dt_execucao` | timestamp without time zone | YES |
| `ds_observacao_execucao` | character varying | YES |

## `tb_proced_subgrupo`  (~67 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_proced_subgrupo` | bigint | NO |
| `co_proced_grupo` | bigint | NO |
| `no_proced_subgrupo` | character varying | NO |
| `dt_competencia` | character varying | NO |
| `nu_ms` | character varying | NO |

## `tb_prof`  (~765 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_prof` | bigint | NO |
| `nu_conselho_classe` | character varying | YES |
| `co_uf_emissora_conselho_classe` | bigint | YES |
| `co_conselho_classe` | bigint | YES |
| `nu_cpf` | character varying | YES |
| `nu_cns` | character varying | YES |
| `no_profissional_filtro` | character varying | YES |
| `dt_nascimento` | date | YES |
| `nu_telefone` | character varying | YES |
| `ds_email` | character varying | YES |
| `ds_cep` | character varying | YES |
| `ds_complemento` | character varying | YES |
| `ds_ponto_referencia` | character varying | YES |
| `ds_logradouro` | character varying | YES |
| `co_uf` | bigint | YES |
| `co_localidade_endereco` | bigint | YES |
| `nu_numero` | character varying | YES |
| `st_sem_numero` | integer | YES |
| `no_bairro` | character varying | YES |
| `no_bairro_filtro` | character varying | YES |
| `tp_logradouro` | bigint | YES |
| `co_usuario` | bigint | YES |
| `no_sexo` | character varying | YES |
| `no_social_profissional` | character varying | YES |
| `no_civil_profissional` | character varying | YES |

## `tb_prof_grupo_ativ_col`  (~0 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_prof_grupo` | bigint | NO |
| `no_prof_grupo` | character varying | YES |
| `nu_cpf` | character varying | YES |
| `nu_cns` | character varying | YES |
| `nu_cnes` | character varying | YES |
| `nu_ine` | character varying | YES |
| `co_cbo_2002` | character varying | YES |
| `co_unico_prof` | character varying | YES |

## `tb_prof_historico_cns`  (~796 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_prof_historico_cns` | bigint | NO |
| `co_prof` | bigint | YES |
| `nu_cns` | character varying | NO |

## `tb_prontuario`  (~43,351 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_prontuario` | bigint | NO |
| `qt_referencia` | bigint | YES |
| `co_prontuario_grupo` | bigint | YES |
| `co_cidadao` | bigint | YES |
| `st_cidadao_processado` | integer | YES |

## `tb_prontuario_grupo_historico`  (~72,921 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_prontuario_grpo_hstrco` | bigint | NO |
| `co_prontuario_grupo` | bigint | YES |
| `co_prontuario` | bigint | YES |
| `dt_unificacao` | timestamp with time zone | YES |

## `tb_prontuario_unidade_saude`  (~0 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_prontuario_unidade_saud` | bigint | NO |
| `co_unidade_saude` | bigint | NO |
| `co_cidadao` | bigint | NO |
| `nu_prontuario` | character varying | NO |

## `tb_unidade_medida`  (~51 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_unidade_medida` | bigint | NO |
| `sg_unidade_medida` | character varying | NO |
| `no_unidade_medida_filtro` | character varying | YES |
| `no_unidade_medida` | character varying | NO |
| `no_unidade_medida_plural` | character varying | YES |

## `tb_unidade_medida_tempo`  (~5 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_unidade_medida_tempo` | bigint | NO |
| `no_unidade_medida_tempo` | character varying | NO |
| `no_identificador` | character varying | NO |

## `tb_unidade_saude`  (~15 linhas)
| coluna | tipo | null |
|---|---|---|
| `nu_licenca_funcionamento` | character varying | YES |
| `tp_unidade_saude` | bigint | YES |
| `co_seq_unidade_saude` | bigint | NO |
| `nu_cnes` | character varying | YES |
| `st_ativo` | integer | YES |
| `nu_cnpj` | character varying | YES |
| `no_unidade_saude` | character varying | YES |
| `no_unidade_saude_filtro` | character varying | YES |
| `nu_telefone_comercial` | character varying | YES |
| `nu_telefone_comercial2` | character varying | YES |
| `nu_telefone_fax` | character varying | YES |
| `ds_email` | character varying | YES |
| `ds_cep` | character varying | YES |
| `ds_complemento` | character varying | YES |
| `ds_ponto_referencia` | character varying | YES |
| `ds_logradouro` | character varying | YES |
| `co_uf` | bigint | YES |
| `co_localidade_endereco` | bigint | YES |
| `nu_numero` | character varying | YES |
| `st_sem_numero` | integer | YES |
| `no_bairro` | character varying | YES |
| `no_bairro_filtro` | character varying | YES |
| `tp_logradouro` | bigint | YES |
| `co_subtp_unidade_saude` | bigint | YES |
| `st_cnes_reset` | integer | YES |

## `tb_unidade_saude_unif_base`  (~0 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_unidade_saude_unif_base` | bigint | NO |
| `nu_cnes` | character varying | YES |
| `st_criado_unificacao` | integer | YES |
| `co_unificacao_base` | bigint | NO |

## `tl_cds_aleitamento_materno`  (~0 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_aleitamento_materno` | bigint | NO |
| `no_cds_aleitamento_materno` | character varying | YES |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |

## `tl_cds_atend_dom_proced`  (~0 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `co_cds_atend_domiciliar` | bigint | NO |
| `co_proced` | bigint | NO |

## `tl_cds_atend_dom_situacao_pres`  (~0 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `co_cds_atend_domiciliar` | bigint | NO |
| `co_cds_situacao_presente` | bigint | NO |

## `tl_cds_atend_domiciliar`  (~102 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `co_seq_cds_atend_domiciliar` | bigint | NO |
| `co_cds_ficha_atend_domiciliar` | bigint | YES |
| `co_cds_turno` | bigint | YES |
| `nu_cartao_sus` | character varying | YES |
| `dt_nascimento` | timestamp with time zone | YES |
| `co_sexo` | bigint | YES |
| `co_local_atend` | bigint | YES |
| `co_ad_modalidade` | bigint | YES |
| `tp_atend_v20` | bigint | YES |
| `co_cid10` | bigint | YES |
| `co_ciap` | bigint | YES |
| `co_ad_destino_v20` | bigint | YES |
| `st_inicio_acompanhamento_obito` | integer | YES |
| `co_ad_destino` | bigint | YES |
| `tp_atend` | bigint | YES |
| `nu_cpf_cidadao` | character varying | YES |

## `tl_cds_atend_individual`  (~174,441 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cds_atend_individual` | bigint | NO |
| `co_cds_ficha_atend_individual` | bigint | YES |
| `co_prontuario` | bigint | YES |
| `nu_cartao_sus` | character varying | YES |
| `nu_prontuario` | character varying | YES |
| `dt_nascimento` | timestamp without time zone | YES |
| `co_local_atend` | bigint | YES |
| `co_cds_aleitamento_materno` | bigint | YES |
| `dt_ultima_menstruacao` | timestamp without time zone | YES |
| `co_cds_pic` | bigint | YES |
| `co_cid10` | bigint | YES |
| `st_ficou_observacao` | integer | YES |
| `st_vacina_em_dia` | integer | YES |
| `nu_idade_gestacional` | integer | YES |
| `co_ad_modalidade` | bigint | YES |
| `nu_peso` | double precision | YES |
| `nu_altura` | double precision | YES |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `co_sexo` | bigint | YES |
| `tp_atend` | bigint | YES |
| `co_cds_turno` | bigint | YES |
| `st_gravidez_planejada` | integer | YES |
| `qt_gestacao_previa` | integer | YES |
| `qt_parto` | integer | YES |
| `co_racionalidade_saude` | bigint | YES |
| `nu_perimetro_cefalico` | numeric | YES |
| `co_cid10_2` | bigint | YES |
| `nu_cpf_cidadao` | character varying | YES |
| `st_nasf` | integer | YES |

## `tl_cds_atend_individual_ciap`  (~262,387 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_atend_individual` | bigint | NO |
| `co_ciap` | bigint | NO |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |

## `tl_cds_atend_individual_condut`  (~188,424 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_atend_individual` | bigint | NO |
| `tp_cds_conduta` | bigint | NO |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |

## `tl_cds_atend_individual_nasf`  (~49,505 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_atend_individual` | bigint | NO |
| `tp_cds_atend_nasf` | bigint | NO |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |

## `tl_cds_atend_odont_tip_vig_buc`  (~26,916 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_atend_odonto` | bigint | NO |
| `tp_cds_vig_saude_bucal` | bigint | NO |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |

## `tl_cds_atend_odonto`  (~26,590 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cds_atend_odonto` | bigint | NO |
| `co_local_atend` | bigint | YES |
| `co_cds_ficha_atend_odonto` | bigint | YES |
| `dt_nascimento` | timestamp without time zone | YES |
| `nu_cartao_sus` | character varying | YES |
| `nu_prontuario` | character varying | YES |
| `st_necessidade_especial` | integer | YES |
| `st_gestante` | integer | YES |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `co_sexo` | bigint | YES |
| `tp_atend` | bigint | YES |
| `co_cds_turno` | bigint | YES |
| `nu_cpf_cidadao` | character varying | YES |
| `st_nasf` | integer | YES |

## `tl_cds_atend_odonto_tipo_cnslt`  (~14,473 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_atend_odonto` | bigint | NO |
| `tp_consulta_odonto` | bigint | NO |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |

## `tl_cds_atend_odonto_tipo_encam`  (~26,632 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_atend_odonto` | bigint | NO |
| `tp_encam_odonto` | bigint | NO |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |

## `tl_cds_atend_odonto_tipo_fornc`  (~1,535 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_atend_odonto` | bigint | NO |
| `tp_fornecimento_odonto` | bigint | NO |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |

## `tl_cds_ativ_col_participante`  (~45,171 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cds_ativ_col_participnt` | bigint | NO |
| `co_cds_ficha_ativ_col` | bigint | YES |
| `nu_cartao_sus` | character varying | YES |
| `dt_nascimento` | timestamp without time zone | YES |
| `st_avaliacao_alterada` | integer | YES |
| `nu_peso` | double precision | YES |
| `nu_altura` | double precision | YES |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `st_cessou_habito_fumar` | integer | YES |
| `st_abandonou_grupo` | integer | YES |
| `co_sexo` | bigint | YES |
| `nu_cpf_cidadao` | character varying | YES |

## `tl_cds_ativ_col_pratica`  (~0 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_ativ_col_pratica` | bigint | NO |
| `no_cds_ativ_col_pratica` | character varying | YES |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `no_identificador` | character varying | YES |

## `tl_cds_ativ_col_publico_alvo`  (~0 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_ativ_col_publico_alvo` | bigint | NO |
| `no_cds_ativ_col_publico_alvo` | character varying | YES |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `no_identificador` | character varying | YES |

## `tl_cds_ativ_col_tema`  (~0 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_ativ_col_tema` | bigint | NO |
| `no_cds_ativ_col_tema` | character varying | YES |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `no_identificador` | character varying | YES |

## `tl_cds_aval_eleg_ad_tipo_inelg`  (~0 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_revisao` | bigint | YES |
| `co_tipo_revisao` | smallint | YES |
| `co_cds_aval_elegibilidade` | bigint | YES |
| `tp_ad_inelegivel` | bigint | YES |

## `tl_cds_aval_eleg_cds_situc_prs`  (~0 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_revisao` | bigint | YES |
| `co_tipo_revisao` | smallint | YES |
| `co_cds_aval_elegibilidade` | bigint | YES |
| `tp_cds_situacao_presente` | bigint | YES |

## `tl_cds_aval_elegibilidade`  (~0 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `co_seq_cds_aval_elegibilidade` | bigint | NO |
| `co_cds_prof_cadastrante` | bigint | YES |
| `co_ad_modalidade` | bigint | YES |
| `co_ad_origem` | bigint | YES |
| `tp_ad_elegivel` | bigint | YES |
| `co_cid10_principal` | bigint | YES |
| `co_cid10_segundo` | bigint | YES |
| `co_cid10_terceiro` | bigint | YES |
| `co_localidade_cidadao` | bigint | YES |
| `co_localidade_cidadao_nasc` | bigint | YES |
| `co_localidade_origem` | bigint | YES |
| `co_nacionalidade` | bigint | YES |
| `co_raca_cor` | bigint | YES |
| `co_sexo` | bigint | YES |
| `tp_logradouro` | bigint | YES |
| `co_uf` | bigint | YES |
| `co_unico_ficha` | character varying | YES |
| `ds_complemento` | character varying | YES |
| `ds_email_cidadao` | character varying | YES |
| `dt_aval_elegibilidade` | timestamp with time zone | YES |
| `dt_nascimento` | timestamp with time zone | YES |
| `no_bairro` | character varying | YES |
| `no_cidadao` | character varying | YES |
| `no_logradouro` | character varying | YES |
| `no_mae_cidadao` | character varying | YES |
| `no_social_cidadao` | character varying | YES |
| `nu_cep` | character varying | YES |
| `nu_cns_cidadao` | character varying | YES |
| `nu_domicilio` | character varying | YES |
| `nu_fone_referencia` | character varying | YES |
| `nu_fone_residencia` | character varying | YES |
| `nu_nis_pis_pasep` | character varying | YES |
| `nu_prontuario` | character varying | YES |
| `st_desconhece_nome_mae` | integer | YES |
| `st_ficha` | integer | YES |
| `st_sem_numero` | integer | YES |
| `tp_cds_origem` | bigint | YES |
| `tp_cds_cuidador` | bigint | YES |
| `ds_versao_ficha` | character varying | YES |
| `co_cds_turno` | bigint | YES |
| `co_pais` | bigint | YES |
| `co_etnia` | bigint | YES |
| `no_pai_cidadao` | character varying | YES |
| `st_desconhece_nome_pai` | integer | YES |
| `dt_naturalizacao` | timestamp with time zone | YES |
| `ds_portaria_naturalizacao` | character varying | YES |
| `dt_entrada_brasil` | timestamp with time zone | YES |
| `nu_cns_cuidador` | character varying | YES |
| `co_cds_prof_at_compartilhado` | bigint | YES |
| `ds_ponto_referencia` | character varying | YES |
| `co_ad_procedencia` | bigint | YES |
| `nu_cpf_cidadao` | character varying | YES |
| `nu_cpf_cuidador` | character varying | YES |

## `tl_cds_cad_domiciliar`  (~42,160 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_prof_cadastrante` | bigint | YES |
| `co_seq_cds_cad_domiciliar` | bigint | NO |
| `co_unico_ficha` | character varying | YES |
| `ds_rg_recusa_cad` | character varying | YES |
| `dt_cad_domiciliar` | timestamp without time zone | YES |
| `st_ficha` | integer | YES |
| `st_recusa_cad` | integer | YES |
| `tp_cds_origem` | bigint | YES |
| `no_bairro` | character varying | YES |
| `nu_cep` | character varying | YES |
| `ds_complemento` | character varying | YES |
| `nu_fone_referencia` | character varying | YES |
| `nu_fone_residencia` | character varying | YES |
| `no_logradouro` | character varying | YES |
| `nu_domicilio` | character varying | YES |
| `co_municipio` | bigint | YES |
| `tp_logradouro` | bigint | YES |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `co_localidade_origem` | bigint | YES |
| `co_uf` | bigint | YES |
| `no_logradouro_filtro` | character varying | YES |
| `st_atualizacao` | integer | YES |
| `co_unico_domicilio` | character varying | YES |
| `st_sem_numero` | integer | YES |
| `st_versao_atual` | integer | YES |
| `ds_versao_ficha` | character varying | YES |
| `ds_ponto_referencia` | character varying | YES |
| `no_instituicao_permanencia` | character varying | YES |
| `st_outros_prof_vinculados` | integer | YES |
| `no_responsavel_tecnico` | character varying | YES |
| `nu_cns_responsavel_tecnico` | character varying | YES |
| `no_cargo_instituicao` | character varying | YES |
| `nu_fone_responsavel_tecnico` | character varying | YES |
| `tp_cds_imovel` | bigint | YES |
| `nu_micro_area` | character varying | YES |
| `st_fora_area` | integer | YES |
| `ds_complemento_filtro` | character varying | YES |
| `st_gerado_automaticamente` | integer | YES |
| `nu_latitude` | double precision | YES |
| `nu_longitude` | double precision | YES |
| `co_tipo_endereco` | bigint | YES |
| `co_dsei` | bigint | YES |
| `co_polo_base` | bigint | YES |
| `co_aldeia` | bigint | YES |
| `co_localidade_aldeia` | bigint | YES |
| `co_uf_aldeia` | bigint | YES |
| `nu_residencia_indigena` | character varying | YES |
| `st_microarea_polo_base` | integer | YES |

## `tl_cds_cad_individual`  (~142,242 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cbo` | bigint | YES |
| `co_municipio` | bigint | YES |
| `co_pais` | bigint | YES |
| `co_cds_prof_cadastrante` | bigint | YES |
| `co_seq_cds_cad_individual` | bigint | NO |
| `co_unico_ficha` | character varying | YES |
| `co_unidade_saude` | bigint | YES |
| `ds_rg_recusa_cad` | character varying | YES |
| `dt_cad_individual` | timestamp without time zone | YES |
| `dt_nascimento_responsavel` | timestamp without time zone | YES |
| `nu_cartao_sus_responsavel` | character varying | YES |
| `nu_pis_pasep` | character varying | YES |
| `st_ficha` | integer | YES |
| `st_recusa_cad` | integer | YES |
| `st_responsavel_familiar` | integer | YES |
| `tp_cds_origem` | bigint | YES |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `co_localidade_origem` | bigint | YES |
| `nu_cns_cidadao` | character varying | YES |
| `no_cidadao` | character varying | YES |
| `no_social_cidadao` | character varying | YES |
| `dt_nascimento` | timestamp without time zone | YES |
| `co_raca_cor` | bigint | YES |
| `co_sexo` | bigint | YES |
| `no_mae_cidadao` | character varying | YES |
| `st_desconhece_nome_mae` | integer | YES |
| `co_nacionalidade` | bigint | YES |
| `nu_celular_cidadao` | character varying | YES |
| `ds_email_cidadao` | character varying | YES |
| `st_atualizacao` | integer | YES |
| `co_unico_ficha_origem` | character varying | YES |
| `st_versao_atual` | integer | YES |
| `co_unico_grupo` | character varying | YES |
| `no_cidadao_filtro` | character varying | YES |
| `ds_versao_ficha` | character varying | YES |
| `co_etnia` | bigint | YES |
| `no_pai_cidadao` | character varying | YES |
| `st_desconhece_nome_pai` | integer | YES |
| `dt_naturalizacao` | timestamp with time zone | YES |
| `ds_portaria_naturalizacao` | character varying | YES |
| `dt_entrada_brasil` | timestamp with time zone | YES |
| `dt_obito` | timestamp with time zone | YES |
| `nu_declaracao_obito` | character varying | YES |
| `nu_micro_area` | character varying | YES |
| `st_fora_area` | integer | YES |
| `st_ficha_inativa` | integer | YES |
| `st_gerado_automaticamente` | integer | YES |
| `nu_cpf_cidadao` | character varying | YES |
| `nu_cpf_responsavel` | character varying | YES |
| `st_erro_inativacao` | integer | YES |

## `tl_cds_cidadao_resposta`  (~3,786,907 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_cad_individual` | bigint | YES |
| `co_pergunta` | bigint | YES |
| `co_pergunta_detalhe` | bigint | YES |
| `st_resposta` | integer | YES |
| `co_seq_cds_cidadao_resposta` | bigint | NO |
| `ds_resposta` | character varying | YES |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |

## `tl_cds_domicilio`  (~14,559 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `co_seq_cds_domicilio` | bigint | NO |
| `tp_logradouro` | bigint | YES |
| `ds_complemento` | character varying | YES |
| `co_municipio` | bigint | YES |
| `no_logradouro` | character varying | YES |
| `no_bairro` | character varying | YES |
| `ds_cep` | character varying | YES |
| `nu_fone_referencia` | character varying | YES |
| `nu_fone_residencia` | character varying | YES |
| `nu_domicilio` | character varying | YES |
| `co_unico_domicilio` | character varying | YES |
| `dt_ultima_atualizacao` | timestamp with time zone | YES |
| `qt_referencia` | bigint | YES |
| `st_sem_numero` | integer | YES |
| `co_uf` | bigint | YES |
| `nu_ine` | character varying | YES |
| `nu_cnes` | character varying | YES |
| `co_unico_ultima_ficha` | character varying | YES |
| `nu_micro_area` | character varying | YES |
| `st_fora_area` | integer | YES |
| `tp_cds_imovel` | bigint | YES |
| `ds_ponto_referencia` | character varying | YES |
| `no_instituicao_permanencia` | character varying | YES |
| `st_outros_prof_vinculados` | integer | YES |
| `no_responsavel_tecnico` | character varying | YES |
| `nu_cns_responsavel_tecnico` | character varying | YES |
| `no_cargo_instituicao` | character varying | YES |
| `nu_contato_responsavel_tecnico` | character varying | YES |
| `nu_latitude` | double precision | YES |
| `nu_longitude` | double precision | YES |

## `tl_cds_domicilio_familia`  (~38,661 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cds_domicilio_familia` | bigint | NO |
| `co_cds_cad_domiciliar` | bigint | YES |
| `co_renda_familiar` | bigint | YES |
| `dt_nascimento` | timestamp without time zone | YES |
| `dt_mudanca` | timestamp without time zone | YES |
| `qt_membros_familia` | integer | YES |
| `nu_prontuario` | character varying | YES |
| `nu_cartao_sus` | character varying | YES |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `st_mudanca` | integer | YES |
| `nu_cpf_cidadao` | character varying | YES |

## `tl_cds_domicilio_resposta`  (~534,399 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cds_domicilio_resposta` | bigint | NO |
| `co_cds_cad_domiciliar` | bigint | YES |
| `co_pergunta` | bigint | YES |
| `co_pergunta_detalhe` | bigint | YES |
| `st_resposta` | integer | YES |
| `ds_resposta` | character varying | YES |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |

## `tl_cds_ficha_atend_domiciliar`  (~5 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `co_seq_cds_ficha_atend_dom` | bigint | NO |
| `dt_ficha` | timestamp with time zone | YES |
| `st_ficha` | integer | YES |
| `tp_cds_origem` | bigint | YES |
| `co_unico_ficha` | character varying | YES |
| `co_cds_prof_principal` | bigint | YES |
| `co_localidade_origem` | bigint | YES |
| `ds_versao_ficha` | character varying | YES |
| `co_cds_prof_atend_comp` | bigint | YES |

## `tl_cds_ficha_atend_indivdl_prf`  (~882 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_ficha_atend_individual` | bigint | NO |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `co_cds_prof` | bigint | NO |

## `tl_cds_ficha_atend_individual`  (~31,841 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cds_ficha_atend_indivdl` | bigint | NO |
| `co_unico_ficha` | character varying | YES |
| `dt_ficha` | timestamp without time zone | YES |
| `st_ficha` | integer | YES |
| `tp_cds_origem` | bigint | YES |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `co_cds_prof` | bigint | YES |
| `co_localidade_origem` | bigint | YES |
| `ds_versao_ficha` | character varying | YES |

## `tl_cds_ficha_atend_odonto`  (~3,554 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cds_ficha_atend_odonto` | bigint | NO |
| `co_unico_ficha` | character varying | YES |
| `dt_ficha` | timestamp without time zone | YES |
| `st_ficha` | integer | YES |
| `tp_cds_origem` | bigint | YES |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `co_cds_prof` | bigint | YES |
| `co_localidade_origem` | bigint | YES |
| `ds_versao_ficha` | character varying | YES |

## `tl_cds_ficha_atend_odonto_prof`  (~274 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_ficha_atend_odonto` | bigint | NO |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `co_cds_prof` | bigint | NO |

## `tl_cds_ficha_ativ_col`  (~7,350 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_inep_escola` | bigint | YES |
| `co_seq_cds_ficha_ativ_col` | bigint | NO |
| `co_unico_ficha` | character varying | YES |
| `ds_local_ativ` | character varying | YES |
| `dt_ativ_col` | timestamp without time zone | YES |
| `hr_fim` | timestamp without time zone | YES |
| `hr_inicio` | timestamp without time zone | YES |
| `qt_avaliacao_alterada` | integer | YES |
| `qt_participante_ativ` | integer | YES |
| `qt_participante_programado` | integer | YES |
| `st_ficha` | integer | YES |
| `tp_cds_ativ_col` | bigint | YES |
| `tp_cds_origem` | bigint | YES |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `co_cds_prof_responsavel` | bigint | YES |
| `co_localidade_origem` | bigint | YES |
| `ds_versao_ficha` | character varying | YES |
| `co_cds_turno` | bigint | YES |
| `nu_cnes` | character varying | YES |
| `co_proced_sigtap` | bigint | YES |
| `st_pse_educacao` | integer | YES |
| `st_pse_saude` | integer | YES |

## `tl_cds_ficha_ativ_col_pratica`  (~10,419 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_ficha_ativ_col` | bigint | NO |
| `co_cds_ativ_col_pratica` | bigint | NO |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |

## `tl_cds_ficha_ativ_col_prof`  (~18,018 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_ficha_ativ_col` | bigint | NO |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `co_cds_prof` | bigint | NO |

## `tl_cds_ficha_ativ_col_pub_alvo`  (~14,398 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_ficha_ativ_col` | bigint | NO |
| `co_cds_ativ_col_publico_alvo` | bigint | NO |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |

## `tl_cds_ficha_ativ_col_tema`  (~4,051 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_ficha_ativ_col` | bigint | NO |
| `co_cds_ativ_col_tema` | bigint | NO |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |

## `tl_cds_ficha_consumo_alimentar`  (~47,490 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `co_seq_cds_ficha_consumo_alim` | bigint | NO |
| `co_cds_prof` | bigint | YES |
| `co_localidade_origem` | bigint | YES |
| `dt_ficha` | timestamp with time zone | YES |
| `nu_cns_cidadao` | character varying | YES |
| `no_identificacao_cidadao` | character varying | YES |
| `dt_nascimento_cidadao` | timestamp with time zone | YES |
| `co_sexo` | bigint | YES |
| `co_local_atend` | bigint | YES |
| `co_qst_questionario_respondido` | bigint | YES |
| `st_ficha` | integer | YES |
| `co_unico_ficha` | character varying | YES |
| `tp_cds_origem` | bigint | YES |
| `ds_versao_ficha` | character varying | YES |
| `nu_cpf_cidadao` | character varying | YES |

## `tl_cds_ficha_proced`  (~31,914 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cds_ficha_proced` | bigint | NO |
| `co_unico_ficha` | character varying | YES |
| `dt_ficha` | timestamp without time zone | YES |
| `qt_afericao_pressao_arterial` | bigint | YES |
| `qt_afericao_temperatura` | bigint | YES |
| `qt_coleta_material` | bigint | YES |
| `qt_curativo_simples` | bigint | YES |
| `qt_glicemia` | bigint | YES |
| `qt_medicao_altura` | bigint | YES |
| `qt_medicao_peso` | bigint | YES |
| `st_ficha` | integer | YES |
| `tp_cds_origem` | bigint | YES |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `co_cds_prof` | bigint | YES |
| `co_localidade_origem` | bigint | YES |
| `ds_versao_ficha` | character varying | YES |

## `tl_cds_ficha_vacinacao`  (~11,699 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `co_seq_cds_ficha_vacinacao` | bigint | NO |
| `co_unico_ficha` | character varying | YES |
| `dt_ficha` | timestamp with time zone | YES |
| `st_ficha` | integer | YES |
| `tp_cds_origem` | bigint | YES |
| `co_cds_prof` | bigint | YES |
| `co_localidade_origem` | bigint | YES |
| `ds_versao_ficha` | character varying | YES |
| `st_cancelado` | integer | YES |
| `nu_revisao` | integer | YES |
| `co_unico_ficha_cancelada` | character varying | YES |

## `tl_cds_ficha_visita_domiciliar`  (~732,158 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cds_ficha_visita_dom` | bigint | NO |
| `co_unico_ficha` | character varying | YES |
| `dt_ficha` | timestamp without time zone | YES |
| `st_ficha` | integer | YES |
| `tp_cds_origem` | bigint | YES |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `co_cds_prof` | bigint | YES |
| `co_localidade_origem` | bigint | YES |
| `ds_versao_ficha` | character varying | YES |

## `tl_cds_ficha_zika_microcefalia`  (~0 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `co_seq_cds_ficha_zica_micrcfl` | bigint | NO |
| `co_cds_turno` | bigint | YES |
| `co_cds_prof` | bigint | YES |
| `nu_cns_cidadao` | character varying | YES |
| `nu_cns_responsavel_familiar` | character varying | YES |
| `dt_ficha_complementar` | timestamp with time zone | YES |
| `st_ficha` | integer | YES |
| `st_enfileirado` | integer | YES |
| `tp_cds_origem` | bigint | YES |
| `co_unico_ficha` | character varying | YES |
| `co_localidade_origem` | bigint | YES |
| `dt_teste_olhinho` | timestamp with time zone | YES |
| `co_teste_olhinho` | bigint | YES |
| `dt_exame_fundo_olho` | timestamp with time zone | YES |
| `co_exame_fundo_olho` | bigint | YES |
| `dt_exame_orelhinha` | timestamp with time zone | YES |
| `co_exame_orelhinha` | bigint | YES |
| `dt_us_transfontanela` | timestamp with time zone | YES |
| `co_us_transfontanela` | bigint | YES |
| `dt_tomografia_computadorizada` | timestamp with time zone | YES |
| `co_tomografia_computadorizada` | bigint | YES |
| `dt_ressonancia_magnetica` | timestamp with time zone | YES |
| `co_ressonancia_magnetica` | bigint | YES |
| `ds_versao_ficha` | character varying | YES |
| `nu_cpf_cidadao` | character varying | YES |
| `nu_cpf_responsavel` | character varying | YES |

## `tl_cds_pic`  (~0 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_pic` | bigint | NO |
| `no_cds_pic` | character varying | YES |
| `no_cds_pic_filtro` | character varying | YES |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |

## `tl_cds_proced`  (~252,103 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_ficha_proced` | bigint | YES |
| `co_local_atend` | bigint | YES |
| `co_seq_cds_proced` | bigint | NO |
| `dt_nascimento` | timestamp without time zone | YES |
| `nu_cartao_sus` | character varying | YES |
| `nu_prontuario` | character varying | YES |
| `st_escuta_inicial` | integer | YES |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `co_sexo` | bigint | YES |
| `co_cds_turno` | bigint | YES |
| `nu_cpf_cidadao` | character varying | YES |

## `tl_cds_prof`  (~1,255 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_seq_cds_prof` | bigint | NO |
| `nu_cns` | character varying | YES |
| `nu_ine` | character varying | YES |
| `nu_cbo_2002` | character varying | YES |
| `nu_cnes` | character varying | YES |
| `co_unico_cds_prof` | character varying | YES |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |

## `tl_cds_tipo_atend_nasf`  (~0 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_tipo_atend_nasf` | bigint | NO |
| `no_cds_tipo_atend_nasf` | character varying | YES |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `no_identificador` | character varying | YES |

## `tl_cds_tipo_ativ_col`  (~0 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_tipo_ativ_col` | bigint | NO |
| `no_cds_tipo_ativ_col` | character varying | YES |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `no_identificador` | character varying | YES |

## `tl_cds_tipo_conduta`  (~0 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_tipo_conduta` | bigint | NO |
| `no_cds_tipo_conduta` | character varying | YES |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `no_identificador` | character varying | YES |

## `tl_cds_tipo_cuidador`  (~0 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `co_cds_tipo_cuidador` | bigint | NO |
| `no_cds_tipo_cuidador` | character varying | YES |
| `no_identificador` | character varying | YES |

## `tl_cds_tipo_imovel`  (~0 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `co_cds_tipo_imovel` | bigint | NO |
| `no_cds_tipo_imovel` | character varying | YES |
| `no_identificador` | character varying | YES |

## `tl_cds_tipo_situacao_presente`  (~0 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `co_cds_tipo_situacao_presente` | bigint | NO |
| `no_cds_tipo_situacao_presente` | character varying | YES |
| `no_identificador` | character varying | YES |

## `tl_cds_tipo_vig_saude_bucal`  (~0 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_tipo_vig_saude_bucal` | bigint | NO |
| `no_cds_tipo_vig_saude_bucal` | character varying | YES |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `no_identificador` | character varying | YES |

## `tl_cds_vacina`  (~287,563 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `co_seq_cds_vacina` | bigint | NO |
| `co_estrategia_vacinacao` | bigint | YES |
| `co_imunobiologico` | bigint | YES |
| `co_dose_imunobiologico` | bigint | YES |
| `ds_lote` | character varying | YES |
| `ds_lote_filtro` | character varying | YES |
| `no_fabricante` | character varying | YES |
| `no_fabricante_filtro` | character varying | YES |
| `co_cds_vacinacao` | bigint | YES |
| `co_grupo_atendimento` | bigint | YES |
| `co_cbo_prescritor` | bigint | YES |
| `co_cid10_motivo_indicacao` | bigint | YES |
| `st_pesquisa_clinica` | integer | YES |
| `ds_anvisa_protocolo_estudo` | character varying | YES |
| `ds_anvisa_protocolo_versao` | character varying | YES |
| `ds_anvisa_numero_registro` | character varying | YES |
| `co_via_adm_vacina` | bigint | YES |
| `co_local_apl_vacina` | bigint | YES |

## `tl_cds_vacinacao`  (~171,734 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `co_seq_cds_vacinacao` | bigint | NO |
| `co_cds_turno` | bigint | YES |
| `nu_prontuario` | character varying | YES |
| `nu_cartao_sus` | character varying | YES |
| `dt_nascimento` | timestamp with time zone | YES |
| `co_sexo` | bigint | YES |
| `co_local_atend` | bigint | YES |
| `st_viajante` | integer | YES |
| `st_comunicante_hanseniase` | integer | YES |
| `st_gestante` | integer | YES |
| `st_puerpera` | integer | YES |
| `co_cds_ficha_vacinacao` | bigint | YES |
| `nu_cpf_cidadao` | character varying | YES |
| `co_condicao_maternal` | bigint | YES |

## `tl_cds_visita_dom_desfecho`  (~0 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_visita_dom_desfecho` | bigint | NO |
| `no_cds_visita_dom_desfecho` | character varying | YES |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `no_identificador` | character varying | YES |

## `tl_cds_visita_dom_motivo`  (~0 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_visita_dom_motivo` | bigint | NO |
| `no_cds_visita_dom_motivo` | character varying | YES |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `no_identificador` | character varying | YES |

## `tl_cds_visita_domiciliar`  (~1,247,977 linhas)
| coluna | tipo | null |
|---|---|---|
| `co_cds_ficha_visita_domiciliar` | bigint | YES |
| `co_seq_cds_visita_domiciliar` | bigint | NO |
| `dt_nascimento` | timestamp without time zone | YES |
| `nu_cartao_sus` | character varying | YES |
| `nu_prontuario` | character varying | YES |
| `st_acompanhada_outro_prof` | integer | YES |
| `co_revisao` | bigint | NO |
| `co_tipo_revisao` | smallint | YES |
| `co_cds_turno` | bigint | YES |
| `co_sexo` | bigint | YES |
| `co_cds_visita_dom_desfecho` | bigint | YES |
| `tp_cds_imovel` | bigint | YES |
| `nu_micro_area` | character varying | YES |
| `st_fora_area` | integer | YES |
| `nu_peso` | numeric | YES |
| `nu_altura` | numeric | YES |
| `nu_cpf_cidadao` | character varying | YES |
| `tp_glicemia` | integer | YES |
| `nu_medicao_pressao_arterial` | character varying | YES |
| `nu_medicao_temperatura` | character varying | YES |
| `nu_medicao_glicemia` | character varying | YES |
| `nu_latitude` | double precision | YES |
| `nu_longitude` | double precision | YES |
| `co_uuid_origem_fcd` | character varying | YES |
