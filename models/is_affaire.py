# -*- coding: utf-8 -*-
from odoo import api, fields, models, _      # type: ignore
from odoo.exceptions import ValidationError, AccessError  # type: ignore


class IsTypeIntervention(models.Model):
    _name = 'is.type.intervention'
    _description = "Type d'intervention"
    _order = 'name'

    name = fields.Char("Type d'intervention", required=True, index=True)
    active = fields.Boolean("Actif", default=True)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name') and vals.get('active', True):
                domain = [
                    ('name', '=', vals['name']),
                    ('active', '=', True)
                ]
                if self.search_count(domain):
                    raise ValidationError(_("Un type d'intervention actif avec ce nom existe déjà."))
        return super().create(vals_list)

    def write(self, vals):
        if 'name' in vals or 'active' in vals:
            name = vals.get('name', self.name)
            active = vals.get('active', self.active)
            if name and active:
                domain = [
                    ('name', '=', name),
                    ('active', '=', True),
                    ('id', '!=', self.id)
                ]
                if self.search_count(domain):
                    raise ValidationError(_("Un type d'intervention actif avec ce nom existe déjà."))
        return super().write(vals)


class IsSecteur(models.Model):
    _name = 'is.secteur'
    _description = "Secteur"
    _order = 'name'

    name   = fields.Char("Secteur", required=True, index=True)
    active = fields.Boolean("Actif", default=True)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name') and vals.get('active', True):
                domain = [
                    ('name', '=', vals['name']),
                    ('active', '=', True)
                ]
                if self.search_count(domain):
                    raise ValidationError(_("Un secteur actif avec ce nom existe déjà."))
        return super().create(vals_list)


    def write(self, vals):
        if 'name' in vals or 'active' in vals:
            name = vals.get('name', self.name)
            active = vals.get('active', self.active)
            if name and active:
                domain = [
                    ('name', '=', name),
                    ('active', '=', True),
                    ('id', '!=', self.id)
                ]
                if self.search_count(domain):
                    raise ValidationError(_("Un secteur actif avec ce nom existe déjà."))
        return super().write(vals)



class IsTypeOffre(models.Model):
    _name = 'is.type.offre'
    _description = "Type d'offre"
    _order = 'name'

    name = fields.Char("Type d'offre", required=True, index=True)


class IsCause(models.Model):
    _name = 'is.cause'
    _description = "Cause"
    _order = 'name'

    name = fields.Char("Cause", required=True, index=True)


class IsAffaireVenduePar(models.Model):
    _name = 'is.affaire.vendue.par'
    _description = "Affaire vendue par"
    _order='user_id'

    affaire_id  = fields.Many2one('is.affaire', 'Affaire vendu par', required=True, ondelete='cascade')
    user_id     = fields.Many2one('res.users', "Affaire vendue par")
    repartition = fields.Integer("% répartition CA vendu")
    commentaire = fields.Char("Commentaire")
 


class IsAffaireTauxJournalier(models.Model):
    _name = 'is.affaire.taux.journalier'
    _description = "Affaire Taux Journalier"
    _rec_name = 'rec_name'


    affaire_id  = fields.Many2one('is.affaire', 'Affaire', required=True, ondelete='cascade')
    unite       = fields.Selection([
            ('heure'        , 'Heure'),
            ('demie_journee', '1/2 journée'),
            ('journee'      , 'Journée'),
            ('participant'  , 'Participant'),
        ], "Unité",default='journee')
    montant = fields.Float("Montant intervention", digits=(14,2))
    commentaire = fields.Char("Commentaire")
    rec_name = fields.Char("Nom du document", compute='_compute_rec_name', readonly=True, store=True)


    @api.depends('montant','unite','commentaire')
    def _compute_rec_name(self):
        for obj in self:
            name="%s€ / %s"%(obj.montant,obj.unite)
            if obj.commentaire:
                name = '%s - %s'%(name,obj.commentaire)
            obj.rec_name = name


    # TODO : name_get ne fonctionne plus avec Odoo 18, il faut créer un champ calculé rec_name
    # def name_get(self):
    #     result = []
    #     for obj in self:
    #         x=str(obj.montant) + '€ / ' + str(obj.unite)
    #         if obj.commentaire:
    #             x+=' - ' + str(obj.commentaire)
    #         result.append((obj.id, x))
    #     return result


    @api.model
    def _name_search(self, name, args=None, operator='ilike', limit=100, name_get_uid=None):
        args = args or []
        ids = []
        if name:
            ids = self._search([('commentaire', '=', name)] + args, limit=limit, access_rights_uid=name_get_uid)
        else:
            ids = self._search(args, limit=limit, access_rights_uid=name_get_uid)
        return self.browse(ids).name_get()


class IsAffaireForfaitJour(models.Model):
    _name = 'is.affaire.forfait.jour'
    _description = "Affaire Forfait frais jour"
    _rec_name = 'rec_name'

    affaire_id  = fields.Many2one('is.affaire', 'Affaire', required=True, ondelete='cascade')
    montant     = fields.Integer("Forfait frais jour")
    nb_jours    = fields.Integer("Nombre de jours (si forfait jour)")
    commentaire = fields.Char("Commentaire")
    rec_name    = fields.Char("Nom du document", compute='_compute_rec_name', readonly=True, store=True)


    @api.depends('montant','commentaire')
    def _compute_rec_name(self):
        for obj in self:
            name="%s€"%(obj.montant)
            if obj.commentaire:
                name = '%s - %s'%(name,obj.commentaire)
            obj.rec_name = name


    # TODO : name_get ne fonctionne plus avec Odoo 18, il faut créer un champ calculé rec_name
    # def name_get(self):
    #     result = []
    #     for obj in self:
    #         txt=str(obj.montant)+'€'
    #         if obj.commentaire:
    #             txt=txt+' - '+obj.commentaire
    #         result.append((obj.id, txt))
    #     return result


    @api.model
    def _name_search(self, name, args=None, operator='ilike', limit=100, name_get_uid=None):
        args = args or []
        ids = self._search(args, limit=limit, access_rights_uid=name_get_uid)
        return self.browse(ids).name_get()


class IsAffaireIntervenant(models.Model):
    _name = 'is.affaire.intervenant'
    _description = "Intervenants liés à l'affaire"
    _rec_name = 'intervenant_id'

    @api.depends('intervenant_id')
    def _compute(self):
        for obj in self:
            obj.type_intervenant=obj.intervenant_id.is_type_intervenant

    affaire_id  = fields.Many2one('is.affaire', 'Affaire', required=True, ondelete='cascade')
    intervenant_id = fields.Many2one('product.product', "Intervenant", domain=[('is_type_intervenant','!=',False)], required=True)
    # Champ related pour compatibilité (utilisateur lié au produit intervenant)
    user_id = fields.Many2one('res.users', string="Utilisateur", related='intervenant_id.is_consultant_id', store=False, readonly=True)
    type_intervenant = fields.Selection([
            ('consultant'   , 'Consultant'),
            ('co-traitant'  , 'Co-traitant'),
            ('sous-traitant', 'Sous-Traitant'),
        ], "Type d'intervenant", compute='_compute', readonly=True, store=True)
    commentaire   = fields.Char("Commentaire")


    # TODO : name_get ne fonctionne plus avec Odoo 18, il faut créer un champ calculé rec_name
    # def name_get(self):
    #     result = []
    #     for obj in self:
    #         name=str(obj.intervenant_id.name)
    #         result.append((obj.id, name))
    #     return result

    # @api.model
    # def _name_search(self, name, args=None, operator='ilike', limit=100, name_get_uid=None):
    #     args = args or []
    #     if name:
    #         ids = self._search([('intervenant_id.name', 'ilike', name)] + args, limit=limit, access_rights_uid=name_get_uid)
    #     else:
    #         ids = self._search(args, limit=limit, access_rights_uid=name_get_uid)
    #     return self.browse(ids).name_get()


class IsAffairePhase(models.Model):
    _name = 'is.affaire.phase'
    _description = "Phases des Affaires"
    _order='name'


    def _compute(self):
        for obj in self:
            activites=self.env['is.activite'].search([('phase_activite_id.affaire_phase_id', '=', obj.id)])
            realise=0
            jours_consommes=0
            nb_realise=0
            for act in activites:
                realise+=act.total_facturable
                jours_consommes+=act.nb_facturable
                nb_realise+=act.nb_realise
            obj.montant_realise=realise
            obj.jours_consommes=jours_consommes
            obj.nb_realise=nb_realise
            sous_phases=self.env['is.affaire.phase.activite'].search([('affaire_phase_id', '=', obj.id)])
            vendu=0
            jours_prevus=0
            for o in sous_phases:
                vendu+=o.total_vendu
                jours_prevus+=o.jours_prevus
            obj.total_vendu=vendu
            obj.jours_prevus=jours_prevus
            obj.montant_restant=obj.total_vendu-realise
            avancement=0
            if vendu>0:
                avancement=100*realise/vendu
            obj.avancement=avancement



    affaire_id      = fields.Many2one('is.affaire', 'Affaire', required=True, ondelete='cascade')
    name            = fields.Char("Phases")
    jours_prevus    = fields.Float("Nb jours prévus"           , digits=(14,2), compute='_compute', readonly=True, store=False)
    jours_consommes = fields.Float("Nb unités facturables"     , digits=(14,2), compute='_compute', readonly=True, store=False, help="Jours facturables des activités")
    nb_realise      = fields.Float("Nb unités réalisées"       , digits=(14,2), compute='_compute', readonly=True, store=False)
    total_vendu     = fields.Float("Total vendu"               , digits=(14,2), compute='_compute', readonly=True, store=False)
    montant_realise = fields.Float("Total facturable"          , digits=(14,2), compute='_compute', readonly=True, store=False)
    montant_restant = fields.Float("Montant facturable restant", digits=(14,2), compute='_compute', readonly=True, store=False)
    avancement      = fields.Integer("Taux de consommation du budget", compute='_compute', readonly=True, store=False)



class IsAffairePhaseActivite(models.Model):
    _name = 'is.affaire.phase.activite'
    _description = "Sous-Phases"
    _order='name'


    @api.depends('montant_vendu','jours_prevus')
    def _compute(self):
        for obj in self:
            obj.total_vendu=obj.montant_vendu*obj.jours_prevus


    @api.depends('jours_prevus')
    def _compute_realise(self):
        for obj in self:
            activites=self.env['is.activite'].search([('phase_activite_id', '=', obj.id)])
            realise=0
            jours_consommes=0
            nb_realise=0
            total_realise=0
            for act in activites:
                realise+=act.total_facturable
                jours_consommes+=act.nb_facturable
                nb_realise+=act.nb_realise
                total_realise+=act.nb_realise*act.montant
            obj.nb_realise      = nb_realise
            obj.total_realise   = total_realise
            obj.montant_realise = realise
            obj.montant_restant=obj.total_vendu-realise
            avancement=0
            if obj.total_vendu>0:
                avancement=100*realise/obj.total_vendu
            obj.avancement=avancement
            obj.jours_consommes=jours_consommes

    affaire_id       = fields.Many2one('is.affaire', 'Affaire'      , required=True, ondelete='cascade')
    affaire_phase_id = fields.Many2one('is.affaire.phase', 'Phase')
    name             = fields.Char("Sous-phase", required=True)
    jours_prevus     = fields.Float("Nb jours prévus"   , digits=(14,2))
    montant_vendu    = fields.Float("Montant vendu unitaire" , digits=(14,2))
    nb_unites        = fields.Float("Nombre d'unités vendues (champ supprimé le 20/09/2020", digits=(14,2))
    total_vendu      = fields.Float("Total vendu"               , digits=(14,2), compute='_compute'        , readonly=True, store=True)
    nb_realise       = fields.Float("Nb unités réalisées"       , digits=(14,2), compute='_compute_realise', readonly=True, store=False)
    jours_consommes  = fields.Float("Nb unités facturables"     , digits=(14,2), compute='_compute_realise', readonly=True, store=False,help="Jours facturables des activités")
    total_realise    = fields.Float("Total réalisé"             , digits=(14,2), compute='_compute_realise', readonly=True, store=False)
    montant_realise  = fields.Float("Total facturable"          , digits=(14,2), compute='_compute_realise', readonly=True, store=False)
    montant_restant  = fields.Float("Montant facturable restant", digits=(14,2), compute='_compute_realise', readonly=True, store=False)
    avancement       = fields.Integer("Taux de consommation du budget", compute='_compute_realise', readonly=True, store=False)


    def acceder_activites_action(self):
        for obj in self:
            res= {
                'name': 'Activités de la phase '+str(obj.name),
                'view_mode': 'tree,form',
                'view_type': 'form',
                'res_model': 'is.activite',
                'type': 'ir.actions.act_window',
                'domain': [['phase_activite_id','=',obj.id]],
            }
            return res

    def creation_activite_action(self):
        for obj in self:
            res= {
                'name': 'Activité',
                'view_mode': 'form',
                'view_type': 'form',
                'res_model': 'is.activite',
                'type': 'ir.actions.act_window',
                'context': {
                    'default_affaire_id'       : obj.affaire_id.id,
                    'default_phase_activite_id': obj.id,
                }
            }
            return res


class IsAffaire(models.Model):
    _name = 'is.affaire'
    _inherit = ['portal.mixin', 'mail.thread', 'mail.activity.mixin']
    _description = "Affaire"
    _order = 'date_creation desc'
    _rec_name = 'rec_name'


    @api.depends('date_creation')
    def _compute(self):
        for obj in self:
            if obj.date_creation:
                obj.annee_creation = str(obj.date_creation)[:4]
            obj.code_long=(obj.annee_creation or '')+'-'+(obj.name or '')

    @api.depends('intervenant_ids')
    def _compute_consultant_ids(self):
        for obj in self:
            ids=[]
            for row in obj.intervenant_ids:
                x=row.intervenant_id.is_consultant_id.id or False
                if x and x not in ids:
                    ids.append(x)
            obj.consultant_ids=[(6,0,ids)]  # Cela remplace automatiquement toutes les relations existantes


    @api.depends('activite_ids')
    def _compute_realise(self):
        for obj in self:
            activites=self.env['is.activite'].search([('affaire_id', '=', obj.id)])
            realise=0
            jours_consommes=0
            jours_realises=0
            for act in activites:
                realise+=act.total_facturable
                jours_consommes+=act.jours_consommes
                jours_realises+=act.jours_realises
            obj.montant_realise=realise
            obj.montant_restant=obj.ca_previsionnel-realise
            obj.jours_consommes=jours_consommes
            obj.jours_realises=jours_realises


    def _compute_total_facure(self):
        for obj in self:
            total_facture_ht   = 0
            total_facture_ttc  = 0
            total_encaissement = 0
            reste_encaissement = 0
            for invoice in obj.facture_ids:
                total_facture_ht   += invoice.amount_untaxed_signed
                total_facture_ttc  += invoice.amount_total_signed
                total_encaissement += invoice.amount_total_signed-invoice.amount_residual_signed
                reste_encaissement += invoice.amount_residual_signed
            obj.total_facture_ht   = total_facture_ht
            obj.total_facture_ttc  = total_facture_ttc
            obj.total_encaissement = total_encaissement
            obj.reste_encaissement = reste_encaissement
            obj.ecart_previsionnel_facture = obj.ca_previsionnel - total_facture_ht

    name                 = fields.Char("Code affaire court", readonly=True, index=True)
    code_long            = fields.Char("Code affaire", compute='_compute', readonly=True, store=True, index=True)
    nature_affaire       = fields.Char("Nature de l'affaire"      , required=True, readonly=False, tracking=True) # states={'offre_en_cours': [('readonly', False)],'affaire_gagnee': [('readonly', False)]})
    partner_id           = fields.Many2one('res.partner', "Client", required=True, tracking=True, index=True,readonly=False, domain=[('customer','=',True),('is_company','=',True)]) # states={'offre_en_cours': [('readonly', False)]})
    type_intervention_id = fields.Many2one('is.type.intervention', "Type d'intervention", 
                                readonly=False, tracking=True) # states={'offre_en_cours': [('readonly', False)]})
    secteur_id           = fields.Many2one('is.secteur', "Secteur", help="Secteur ou Type de politique publique",
                                readonly=False, tracking=True) # states={'offre_en_cours': [('readonly', False)]})
    type_offre_id        = fields.Many2one('is.type.offre', "Type d'offre",
                                readonly=False, tracking=True) # states={'offre_en_cours': [('readonly', False)]})
    date_creation        = fields.Date("Date de création", default=lambda *a: fields.Date.today(),
                                readonly=False, tracking=True) # states={'offre_en_cours': [('readonly', False)]})
    annee_creation       = fields.Char("Année", compute='_compute', readonly=True, store=True)
    createur_id          = fields.Many2one('res.users', "Créateur", default=lambda self: self.env.user, readonly=False, tracking=True) # states={'offre_en_cours': [('readonly', False)]})
    ca_previsionnel      = fields.Float("CA prévisionnel", digits=(14,2), readonly=False, tracking=True) # states={'offre_en_cours': [('readonly', False)]})
    montant_realise      = fields.Float("Montant réalisé"        , digits=(14,2), tracking=True, compute='_compute_realise', readonly=True, store=False)
    montant_restant      = fields.Float("Montant restant"        , digits=(14,2), tracking=True, compute='_compute_realise', readonly=True, store=False)
    jours_prevus         = fields.Float("Nb jours prévus"   , digits=(14,2), tracking=True, readonly=False) # states={'offre_en_cours': [('readonly', False)]})
    jours_consommes      = fields.Float("Nb jours consommés", digits=(14,2), compute='_compute_realise', readonly=True, store=False,help="Jours facturables des activités")
    jours_realises       = fields.Float("Nb jours réalisés" , digits=(14,2), compute='_compute_realise', readonly=True, store=False,help="Jours réalisés des activités")
    jours_restant_facturer = fields.Float("Jours restant à facturer", digits=(14,2), tracking=True, help="Pour suivi ACR")
    remarque_suivi_acr     = fields.Char("Remarque suivi ACR", tracking=True)
    fiscal_position_id   = fields.Many2one('account.fiscal.position', "Position fiscale",
                                readonly=False, tracking=True) # states={'offre_en_cours': [('readonly', False)]})
    proposition_ids      = fields.Many2many('ir.attachment', 'is_affaire_propositions_rel', 'doc_id', 'file_id', 'Propositions commerciales')

    relance_date         = fields.Date("Relance commerciale", tracking=True)
    relance_commentaire  = fields.Text("Commentaire relance commerciale", tracking=True)

    cause_id             = fields.Many2one('is.cause', "Cause si offre perdue", tracking=True)
    commentaire          = fields.Char("Commentaire si offre perdue", tracking=True)
    date_signature       = fields.Date("Date de signature de l'affaire", tracking=True)
    date_solde           = fields.Date("Date de solde de l'affaire", tracking=True)
    vendue_par_ids       = fields.One2many('is.affaire.vendue.par', 'affaire_id', 'Affaire vendue par')
    responsable_id       = fields.Many2one('res.users', "Responsable de l'affaire", tracking=True)

    nature_frais = fields.Selection([
            ('frais_inclus' , 'Frais inclus'),
            ('forfait'      , 'Forfait'),
            ('au_reel'      , 'Au réel'),
            ('reel_plafonne', 'Réel plafonné')
        ], "Nature des frais", tracking=True)
    forfait_jours_ids  = fields.One2many('is.affaire.forfait.jour', 'affaire_id', ' Forfait frais jour')

    correspondant_id = fields.Many2one('res.partner', "Correspondant facturation", tracking=True)
    state                = fields.Selection([
            ('offre_en_cours', 'Offre en cours'),
            ('affaire_gagnee', 'Affaire gagnée'),
            ('affaire_soldee', 'Affaire soldée'),
            ('offre_perdue'  , 'Offre perdue')
        ], "État", index=True, default='offre_en_cours', tracking=True)
    taux_ids           = fields.One2many('is.affaire.taux.journalier', 'affaire_id', ' Taux journalier')


    intervenant_ids    = fields.One2many('is.affaire.intervenant', 'affaire_id', "Intervenants liés à l'affaire")
    consultant_ids     = fields.Many2many('res.users','is_affaire_consultant_rel','affaire_id','consultant_id', string="Consultants liés à cette affaire", compute='_compute_consultant_ids', readonly=True, store=True)
    # Indique si l'utilisateur connecté fait partie des intervenants de l'affaire
    user_is_intervenant = fields.Boolean("L'utilisateur est intervenant", compute='_compute_user_is_intervenant', readonly=True, store=False)

    convention_ids     = fields.Many2many('ir.attachment', 'is_affaire_convention_rel', 'doc_id', 'file_id', 'Conventions / Contrats')
    activer_phases     = fields.Boolean("Activer la gestion des phases", default=False, tracking=True)
    phase_ids          = fields.One2many('is.affaire.phase', 'affaire_id', 'Phases')
    activite_phase_ids = fields.One2many('is.affaire.phase.activite', 'affaire_id', 'Sous-phases')
    activite_ids       = fields.One2many('is.activite', 'affaire_id', 'Activités')
    frais_ids          = fields.One2many('is.frais'   , 'affaire_id', 'Frais')
    suivi_temps_ids    = fields.One2many('is.suivi.temps', 'affaire_id', 'Suivi du temps')
    facture_ids        = fields.One2many('account.move', 'is_affaire_id', 'Factures')

    facture_st_ids     = fields.One2many('is.facture.st', 'affaire_id', 'Factures ST')

    total_facture_ht   = fields.Float('Total facturé HT'  , digits=(14,2), compute='_compute_total_facure', readonly=True, store=False)
    total_facture_ttc  = fields.Float('Total facturé TTC' , digits=(14,2), compute='_compute_total_facure', readonly=True, store=False)
    total_encaissement = fields.Float('Total encaissement', digits=(14,2), compute='_compute_total_facure', readonly=True, store=False)
    reste_encaissement = fields.Float('Reste à encaisser' , digits=(14,2), compute='_compute_total_facure', readonly=True, store=False)
    ecart_previsionnel_facture = fields.Float("Ecart prévisionnel-facturé", digits=(14,2), compute='_compute_total_facure', readonly=True, store=False)

    is_dynacase_ids    = fields.Many2many('is.dynacase', 'is_affaire_dynacase_rel', 'doc_id', 'dynacase_id', 'Ids Dynacase', readonly=True, groups="base.group_system", copy=False)
    active             = fields.Boolean("Affaire active", default=True, tracking=True)
    rec_name           = fields.Char("Nom de l'activité", compute='_compute_rec_name', readonly=True, store=True, tracking=True)
    alerte             = fields.Text("Alerte", compute='_compute_alerte', readonly=True, store=False)


    @api.depends('convention_ids','proposition_ids')
    def _compute_alerte(self):
        for obj in self:
            alerte=[]
            if obj.state=='affaire_gagnee':
                if len(obj.convention_ids)==0:
                    alerte.append("Il manque les documents 'Conventions / Contrats'")
                if len(obj.proposition_ids)==0:
                    alerte.append("Il manque les documents 'Propositions commerciales'")
            if len(alerte)==0:
                alerte=False
            else:
                alerte = '\n'.join(alerte)
            obj.alerte = alerte





    @api.depends('code_long','nature_affaire','partner_id.name')
    def _compute_rec_name(self):
        for obj in self:
            name="[%s] %s (%s)"%(obj.code_long,obj.nature_affaire,obj.partner_id.name)
            obj.rec_name = name

    @api.depends('consultant_ids')
    def _compute_user_is_intervenant(self):
        current_user_id = self.env.user.id
        for obj in self:
            # Est vrai si l'utilisateur courant est dans la liste des consultants/intervenants
            obj.user_is_intervenant = current_user_id in obj.consultant_ids.ids


    @api.onchange('partner_id')
    def _onchange_partner_id(self):
        secteur_id = False
        if self.partner_id:
            secteur_id = self.partner_id.is_secteur_id.id
        self.secteur_id = secteur_id


    # TODO : name_get ne fonctionne plus avec Odoo 18, il faut créer un champ calculé rec_name
    # def name_get(self):
    #     result = []
    #     for obj in self:
    #         result.append((obj.id, '['+str(obj.code_long)+'] '+str(obj.nature_affaire)+' ('+obj.partner_id.name+')'))
    #     return result


    # @api.model
    # def _name_search(self, name, args=None, operator='ilike', limit=100, name_get_uid=None):
    #     args = args or []
    #     ids = []
    #     if name:
    #         ids = self._search(['|','|',('code_long', 'ilike', name),('nature_affaire', 'ilike', name),('partner_id.name', 'ilike', name)] + args, limit=limit, access_rights_uid=name_get_uid)
    #     else:
    #         ids = self._search(args, limit=limit, access_rights_uid=name_get_uid)
    #     return self.browse(ids).name_get()


    # @api.model
    # def create(self, vals):
    #     vals['name'] = self.env['ir.sequence'].next_by_code('is.affaire')
    #     res = super(IsAffaire, self).create(vals)
    #     return res


    def _is_api_check(self):
        #** Comptes API : aucune écriture (une règle de refus serait inopérante,
        #** car additionnée aux règles de base.group_user)
        if not self.env.su and self.env.user.has_group('is_opta_s18.is_api_lecture_group'):
            raise AccessError(_("Les comptes API ne peuvent pas modifier les affaires."))


    @api.model_create_multi
    def create(self, vals_list):
        self._is_api_check()
        for vals in vals_list:
            vals['name'] = self.env['ir.sequence'].next_by_code('is.affaire')
        records = super().create(vals_list)
        # Normaliser les attachments ajoutés à la création (proposition_ids / convention_ids)
        for rec in records:
            rec._link_attachments_to_self()
        return records





    # def write(self, vals):
    #     res=super(IsAffaire, self).write(vals)
    #     if 'responsable_id' in vals:
    #         res_model, res_id = self.env['ir.model.data'].get_object_reference('is_opta_s', 'is_administratif_group')
    #         group = self.env[res_model].browse(res_id) 
    #         if self.createur_id!=self.env.user and self.env.user not in group.users:
    #             raise ValidationError("Il n'y a que le créateur de l'affaire qui est autorisé à modifier le responsable de l'affaire")
    #     return res

    def creer_notification(self, subject):
        for obj in self:
            vals={
                'subject'       : subject,
                'body'          : subject, 
                'body_html'     : subject, 
                'model'         : self._name,
                'res_id'        : obj.id,
                # 'notification'  : True,
                'message_type'  : 'comment',
            }
            email=self.env['mail.mail'].sudo().create(vals)

    # -- Attachments helpers -------------------------------------------------
    def _link_attachments_to_self(self):
        """Assure que les pièces jointes liées via les M2M ont res_model/res_id.
        Utile pour les widgets many2many_binary qui peuvent créer des attachments
        orphelins (res_id = 0/null) si le contexte n'est pas complet.
        """
        for obj in self:
            for m2m_field in ('proposition_ids', 'convention_ids'):
                atts = obj[m2m_field]
                # Ne corriger que les PJ orphelines (res_id vide/0) ou sans res_model
                to_fix = atts.filtered(lambda a: (not a.res_id or a.res_id == 0) or not a.res_model)
                if to_fix:
                    to_fix.write({'res_model': self._name, 'res_id': obj.id})

    def write(self, vals):
        self._is_api_check()
        res = super().write(vals)
        # Si des M2M ont pu être modifiés, normaliser.
        fields_touched = set(vals.keys())
        if {'proposition_ids', 'convention_ids'} & fields_touched:
            self._link_attachments_to_self()
        return res

    def unlink(self):
        self._is_api_check()
        return super().unlink()

    def action_reparer_attachments(self):
        """Action serveur pour réparer les PJ: force res_model/res_id = is.affaire / id
        pour toutes les PJ liées via propositions/conventions et sans res_id.
        """
        self._link_attachments_to_self()
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Réparation terminée'),
                'message': _('Les pièces jointes ont été normalisées (res_model/res_id).'),
                'sticky': False,
            }
        }

    def vers_affaire_gagnee(self):
        for obj in self:
            #self.creer_notification('Vers affaire gagnée')
            obj.state='affaire_gagnee'

    def vers_offre_en_cours(self):
        for obj in self:
            obj.sudo().write({'state': 'offre_en_cours'})
            self.creer_notification('Vers Offre en cours')


    def vers_offre_perdue(self):
        for obj in self:
            self.creer_notification('Vers Offre perdue')
            obj.state='offre_perdue'

    def vers_affaire_soldee(self):
        for obj in self:
            self.creer_notification('Vers Affaire soldée')
            obj.state='affaire_soldee'


    def de_affaire_soldee_vers_gagnee(self):
        for obj in self:
            obj.sudo().write({'state': 'affaire_gagnee'})
            self.creer_notification('de Affaire soldée vers Affaire gagnée')


    def creation_activite(self):
        for obj in self:
            res= {
                'name': 'Activité',
                'view_mode': 'form',
                'view_type': 'form',
                'res_model': 'is.activite',
                'type': 'ir.actions.act_window',
                'context': {'default_affaire_id': obj.id }
            }
            return res


    def creation_frais(self):
        for obj in self:
            res= {
                'name': 'Frais',
                'view_mode': 'form',
                'view_type': 'form',
                'res_model': 'is.frais',
                'type': 'ir.actions.act_window',
                'context': {'default_affaire_id': obj.id }
            }
            return res


    def creation_facture(self):
        for obj in self:
            #** Recherche du client facturable sur les activités ***************
            partner_id=obj.partner_id.id
            for act in obj.activite_ids:
                if act.invoice_id.id==False:
                    partner_id=act.partner_id.id
                    break
            #*******************************************************************
            res= {
                'name': 'Facture',
                'view_mode': 'form',
                'view_type': 'form',
                'res_model': 'account.move',
                'type': 'ir.actions.act_window',
                'view_id': self.env.ref('account.view_move_form').id,
                'domain': [('move_type','=','out_invoice')],
                'context': {
                    'default_partner_id': partner_id,
                    'default_is_affaire_id': obj.id,
                    'default_move_type' : 'out_invoice',
                    # 'default_journal_type' : 'sale',
                }
            }
            return res



    def recopier_phases(self):
        for obj in self:
            for phase in obj.phase_ids:
                # Vérifie si une sous-phase existe déjà pour cette phase
                sous_phases = self.env['is.affaire.phase.activite'].search([
                    ('affaire_phase_id', '=', phase.id),
                    ('affaire_id', '=', obj.id)
                ])
                if not sous_phases:
                    self.env['is.affaire.phase.activite'].create({
                        'affaire_id': obj.id,
                        'affaire_phase_id': phase.id,
                        'name': phase.name,
                        'jours_prevus': phase.jours_prevus,
                        'montant_vendu': 0.0,  # ou phase.montant si disponible
                    })