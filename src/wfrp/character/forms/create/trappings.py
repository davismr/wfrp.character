from flask import redirect
from flask import render_template
from flask import url_for
from wtforms import RadioField
from wtforms import SubmitField
from wtforms.validators import DataRequired

from wfrp.data.careers.data import CAREER_BY_CLASS
from wfrp.data.dice import roll_d10
from wfrp.data.trappings.armour import ARMOUR_DATA
from wfrp.data.trappings.career_class import get_class_trappings
from wfrp.data.trappings.weapons import WEAPONS_DATA

from wfrp.character.database import db
from wfrp.character.forms.create.base import BaseCreateForm
from wfrp.character.forms.create.base import BaseCreateFormView


class TrappingsFormView(BaseCreateFormView):
    def _get_wealth(self):
        standing = self.character.career_standing
        if self.character.career_tier == "Brass":
            wealth = {"brass": 0}
            for i in range(standing):
                wealth["brass"] += roll_d10() + roll_d10()
        elif self.character.career_tier == "Silver":
            wealth = {"silver": 0}
            for i in range(standing):
                wealth["silver"] += roll_d10()
        elif self.character.career_tier == "Gold":
            wealth = {"gold": standing}
        return wealth

    def initialise_form(self):
        if not self.character.create_data:
            career_class = CAREER_BY_CLASS[self.character.career]
            self.character.create_data["class"] = get_class_trappings(career_class)
            self.character.create_data["career"] = self.character.career_data()[
                self.character.career_title
            ]["trappings"]
            self.character.create_data["wealth"] = self._get_wealth()
            db.session.commit()

    def get_form(self):
        class TrappingsForm(BaseCreateForm):
            submit = SubmitField("Select Trappings")

        class ClassTrappingsForm(BaseCreateForm):
            pass

        class CareerTrappingsForm(BaseCreateForm):
            pass

        class WealthForm(BaseCreateForm):
            pass

        self.initialise_form()
        class_trappings = self.character.create_data["class"]
        career_trappings = self.character.create_data["career"]
        wealth = self.character.create_data["wealth"]
        for trapping in class_trappings:
            if " or " in trapping:
                choices = trapping.split(" or ")
            else:
                choices = [trapping]
            setattr(
                ClassTrappingsForm,
                trapping,
                RadioField(
                    trapping,
                    choices=choices,
                    default=trapping,
                    validators=[DataRequired()],
                ),
            )
        for trapping in career_trappings:
            if isinstance(trapping, dict):
                choices = list(trapping.values())[0]
            elif " or " in trapping:
                choices = trapping.split(" or ")
            else:
                choices = [trapping]
            setattr(
                CareerTrappingsForm,
                "trapping",
                RadioField(
                    "trapping",
                    choices=choices,
                    default="trapping",
                    validators=[DataRequired()],
                ),
            )
        wealth = self.character.create_data["wealth"]
        if "brass" in wealth:
            default_wealth = f"{wealth['brass']} Brass Pennies"
        elif "silver" in wealth:
            default_wealth = f"{wealth['silver']} Silver Shillings"
        elif "gold" in wealth:
            default_wealth = f"{wealth['gold']} Gold Crowns"
        setattr(
            WealthForm,
            default_wealth,
            RadioField(
                default_wealth,
                choices=[default_wealth],
                default=default_wealth,
                validators=[DataRequired()],
            ),
        )
        setattr(TrappingsForm, "class_trappings", ClassTrappingsForm())
        setattr(TrappingsForm, "career_trappings", CareerTrappingsForm())
        setattr(TrappingsForm, "wealth", WealthForm())
        form = TrappingsForm()
        return form

    def get(self, id):
        self.get_character(id)
        form = self.get_form()
        return render_template(
            "create/trappings.jinja2", form=form, character=self.character
        )

    def post(self, id):
        self.get_character(id)
        form = self.get_form()
        if form.validate_on_submit():
            self.update_character(form)
            next_url = url_for("create_name", id=self.character.id)
            return redirect(next_url)
        return render_template(
            "create/trappings.jinja2", form=form, character=self.character
        )

    def update_character(self, form):
        trappings = []
        for item in form.career_trappings.data:
            if item != "csrf_token":
                trappings.append(form.career_trappings.data[item])
        for item in form.class_trappings.data:
            if item != "csrf_token":
                trappings.append(form.class_trappings.data[item])
        for trapping in trappings:
            if trapping in WEAPONS_DATA:
                self.character.weapons.append(trapping)
            elif trapping in ARMOUR_DATA:
                self.character.armour.append(trapping)
            else:
                self.character.trappings.append(trapping)
        for item in self.character.create_data["wealth"]:
            if item == "brass":
                self.character.brass_pennies = self.character.create_data["wealth"][
                    "brass"
                ]
            elif item == "silver":
                self.character.silver_shillings = self.character.create_data["wealth"][
                    "silver"
                ]
            elif item == "gold":
                self.character.gold_crowns = self.character.create_data["wealth"][
                    "gold"
                ]
        self.character.status = "Name"
        self.character.create_data = {}
        db.session.commit()
