from odoo import models,fields,api
from odoo.exceptions import ValidationError

class MrpProduction(models.Model):
	_inherit="mrp.production"
	
	urgent = fields.Boolean(string="Urgent",store=True)
    
    #Code for schedule action 
	def _cron_mark_set_MO(self):
		mos=self.search([('urgent','=',False),
			('origin','!=',False)])
		mos.write({'urgent':True})
		
	'''@api.constrains('product_id')
				def _check_manufactured_product(self):
					for mo in self:
						if mo.product_id.product_tmpl_id.product_nature != 'manufactured':
							raise ValidationError("Only Manufactured Decor products can be produced.")'''


	
	def button_mark_done(self):
		res = super().button_mark_done()

		for mo in self:
			eco = 'eco'
			for move in mo.move_raw_ids:
				if move.product_id.product_tmpl_id.eco_grade == 'non_eco':
					eco = 'non_eco'
					break

			product = mo.product_id.product_tmpl_id
			product.write({'eco_grade': eco,})

		return res

class MrpBom(models.Model):
	_inherit = 'mrp.bom'

	@api.constrains('bom_line_ids')
	def _check_bom_components(self):
		for bom in self:
			for line in bom.bom_line_ids:
				nature = line.product_id.product_tmpl_id.categ_id
				if nature not in ('Raw Material', 'Manufacture Decor'):
					raise ValidationError("Only Raw Materials or Manufacture Decor components are allowed in BOM.")

class StockMove(models.Model):
	_inherit = 'stock.move'

	@api.constrains('product_id')
	def _check_raw_material_in_production(self):
		for move in self:
			if move.raw_material_production_id:
				nature = move.product_id.product_tmpl_id.categ_id
				if nature not in ('Raw Material', 'Manufacture Decor'):
					raise ValidationError(
                        "Invalid component in manufacturing operation."
                    )
