# -*- coding: utf-8 -*-
from odoo import api, fields, models  # type: ignore
from datetime import datetime,timedelta,date


class IsDynacase(models.Model):
    _name = 'is.dynacase'
    _description = "Dynacase (pour import dynacase dans odoo)"
    _order = 'name'

    name  = fields.Char("id Dynacase", required=True, index=True)
    title = fields.Char("title Dynacase")


class ResUsers(models.Model):
    _inherit = 'res.users'

    @api.depends('is_nb_jours','is_salaire_an')
    def _compute_is_salaire_jour(self):
        for obj in self:
            is_salaire_jour = 0
            if obj.is_salaire_an>0 and obj.is_nb_jours>0:
                is_salaire_jour = float(obj.is_salaire_an/obj.is_nb_jours)
            obj.is_salaire_jour=is_salaire_jour


    is_initiales          = fields.Char('Initiales pour Chrono')
    is_compte_general     = fields.Char('Compte général')
    is_google_agenda_ical = fields.Text('Adresse privée iCal Google Agenda')
    is_dynacase_ids       = fields.Many2many('is.dynacase', 'res_users_dynacase_rel', 'doc_id', 'dynacase_id', 'Ids Dynacase', readonly=True, groups="base.group_system", copy=False)
    is_nb_jours             = fields.Integer('Nombre de jours travaillables par an')
    is_salaire_an           = fields.Integer('Salaire brut chargé par an')
    is_salaire_jour         = fields.Float('Salaire journalier', digits=(14,2), compute='_compute_is_salaire_jour', readonly=True, store=True)
    is_taux_disponibilite   = fields.Integer('Taux de disponibilité', help="Pour suivi ACR")
    is_can_edit_taux        = fields.Boolean('Peut modifier le taux', compute='_compute_can_edit_taux', store=False)

    @api.depends_context('uid')
    def _compute_can_edit_taux(self):
        is_erp_manager = self.env.user.has_group('base.group_erp_manager')
        for obj in self:
            obj.is_can_edit_taux = (obj.id == self.env.uid) or is_erp_manager

    def _rpc_api_keys_only(self):
        #** API (XML-RPC, JSON-RPC) : clés d'API seulement, mot de passe refusé
        #** (essais de mots de passe par l'API non vus par fail2ban : pas d'IP dans le journal)
        return True


    # @api.model
    # def create(self, vals):
    #     #TODO : Cela permet de désactiver l'envoi du mail d'invitation lors de la création d'un utilisateur
    #     user = super(ResUsers, self.with_context(no_reset_password=True)).create(vals)
    #     return user

