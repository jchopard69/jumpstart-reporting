#!/usr/bin/env python3
"""
Generateur de templates PPTX lisibles et faciles a automatiser.
Style bold, premium, minimal.
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
import json
import os


def hex_to_rgb(hex_color):
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i : i + 2], 16) for i in (0, 2, 4))


def tint(color, factor=0.15):
    r, g, b = color
    return (
        int(r + (255 - r) * factor),
        int(g + (255 - g) * factor),
        int(b + (255 - b) * factor),
    )


class TemplateBuilder:
    def __init__(self, client_name, primary_color="#0066CC"):
        self.prs = Presentation()
        self.prs.slide_width = Inches(16)
        self.prs.slide_height = Inches(9)
        self.client_name = client_name
        self.primary_color = hex_to_rgb(primary_color)
        self.secondary_color = (245, 247, 250)
        self.title_font = "Avenir Next"

    def _set_font(self, run, size, bold=False, color=None):
        run.font.name = self.title_font
        run.font.size = Pt(size)
        run.font.bold = bold
        if color:
            run.font.color.rgb = RGBColor(*color)

    def _add_footer(self, slide):
        footer = slide.shapes.add_textbox(Inches(11), Inches(8.4), Inches(4.5), Inches(0.4))
        tf = footer.text_frame
        tf.text = "{{footer_text}}"
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.RIGHT
        self._set_font(p.runs[0], 10, color=(120, 120, 120))

    def _add_title(self, slide, text):
        title = slide.shapes.add_textbox(Inches(0.8), Inches(0.5), Inches(14.5), Inches(0.8))
        tf = title.text_frame
        tf.text = text
        p = tf.paragraphs[0]
        self._set_font(p.runs[0], 34, bold=True, color=self.primary_color)

    def _badge(self, slide, left, top, width, height, tag):
        badge = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
        )
        badge.fill.solid()
        badge.fill.fore_color.rgb = RGBColor(255, 255, 255)
        badge.line.color.rgb = RGBColor(220, 220, 220)
        badge.line.width = Pt(1)
        tf = badge.text_frame
        tf.text = tag
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        self._set_font(p.runs[0], 11, bold=True, color=(40, 40, 40))

    def add_cover_slide(self):
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        background = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, 0, 0, self.prs.slide_width, self.prs.slide_height
        )
        background.fill.solid()
        background.fill.fore_color.rgb = RGBColor(*self.primary_color)
        background.line.fill.background()

        title_box = slide.shapes.add_textbox(Inches(1), Inches(3), Inches(14), Inches(1))
        tf = title_box.text_frame
        tf.text = "Social Media Reporting"
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        self._set_font(p.runs[0], 44, bold=True, color=(255, 255, 255))

        period_box = slide.shapes.add_textbox(Inches(1), Inches(4.2), Inches(14), Inches(0.7))
        tf = period_box.text_frame
        tf.text = "{{period_label}}"
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        self._set_font(p.runs[0], 24, color=(255, 255, 255))

        client_box = slide.shapes.add_textbox(Inches(1), Inches(7.8), Inches(14), Inches(0.6))
        tf = client_box.text_frame
        tf.text = f"JumpStart Studio | {self.client_name}"
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        self._set_font(p.runs[0], 16, color=(255, 255, 255))

    def add_summary_slide(self):
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self._add_title(slide, "Resume general")
        summary_box = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1), Inches(1.8), Inches(14), Inches(6)
        )
        summary_box.fill.solid()
        summary_box.fill.fore_color.rgb = RGBColor(*self.secondary_color)
        summary_box.line.fill.background()

        summary = slide.shapes.add_textbox(Inches(1.4), Inches(2.2), Inches(13.2), Inches(5.2))
        tf = summary.text_frame
        tf.text = "{{summary_text}}"
        tf.word_wrap = True
        p = tf.paragraphs[0]
        self._set_font(p.runs[0], 20, color=(40, 40, 40))
        self._add_footer(slide)

    def add_global_stats_slide(self):
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self._add_title(slide, "Statistiques globales")
        subtitle = slide.shapes.add_textbox(Inches(1), Inches(1.2), Inches(14), Inches(0.4))
        tf = subtitle.text_frame
        tf.text = "sur l'ensemble des reseaux sociaux"
        p = tf.paragraphs[0]
        self._set_font(p.runs[0], 14, color=(110, 110, 110))

        stats = [
            ("{{global.followers}}", "Abonnes", "{{global.followers_delta_badge}}"),
            ("{{global.impressions}}", "Impressions", "{{global.impressions_delta_badge}}"),
            ("{{global.interactions}}", "Interactions", "{{global.interactions_delta_badge}}"),
        ]
        x_positions = [0.9, 5.5, 10.1]
        for i, (value, label, delta) in enumerate(stats):
            box = slide.shapes.add_shape(
                MSO_SHAPE.ROUNDED_RECTANGLE,
                Inches(x_positions[i]), Inches(2.1), Inches(4.8), Inches(4.4)
            )
            box.fill.solid()
            box.fill.fore_color.rgb = RGBColor(*self.secondary_color)
            box.line.fill.background()

            value_box = slide.shapes.add_textbox(
                Inches(x_positions[i] + 0.2), Inches(2.7), Inches(4.4), Inches(1)
            )
            tf = value_box.text_frame
            tf.text = value
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            self._set_font(p.runs[0], 36, bold=True, color=self.primary_color)

            label_box = slide.shapes.add_textbox(
                Inches(x_positions[i] + 0.2), Inches(3.8), Inches(4.4), Inches(0.6)
            )
            tf = label_box.text_frame
            tf.text = label
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            self._set_font(p.runs[0], 16, color=(70, 70, 70))

            self._badge(slide, x_positions[i] + 1.0, 4.7, 2.8, 0.5, delta)

        self._add_footer(slide)

    def add_content_stats_slide(self):
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self._add_title(slide, "Stats contenus")
        stats = [
            ("{{content.videos}}", "Videos publiees", "{{content.videos_text}}"),
            ("{{content.pending_shoots}}", "Tournages en attente", "{{content.pending_text}}"),
            ("{{content.days_used}}", "Jours consommes", "{{content.days_used_text}}"),
            ("{{content.shoot_days_text}}", "Jours de tournage", "{{content.shoot_days_text}}"),
        ]
        x_positions = [0.6, 4.6, 8.6, 12.6]
        for i, (value, label, detail) in enumerate(stats):
            box = slide.shapes.add_shape(
                MSO_SHAPE.ROUNDED_RECTANGLE,
                Inches(x_positions[i]), Inches(2.0), Inches(3.6), Inches(5.6)
            )
            box.fill.solid()
            box.fill.fore_color.rgb = RGBColor(*self.secondary_color)
            box.line.fill.background()

            value_box = slide.shapes.add_textbox(
                Inches(x_positions[i] + 0.2), Inches(2.4), Inches(3.2), Inches(0.8)
            )
            tf = value_box.text_frame
            tf.text = value
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            self._set_font(p.runs[0], 24, bold=True, color=self.primary_color)

            label_box = slide.shapes.add_textbox(
                Inches(x_positions[i] + 0.2), Inches(3.1), Inches(3.2), Inches(0.5)
            )
            tf = label_box.text_frame
            tf.text = label
            p = tf.paragraphs[0]
            self._set_font(p.runs[0], 11, color=(90, 90, 90))

            detail_box = slide.shapes.add_textbox(
                Inches(x_positions[i] + 0.2), Inches(3.7), Inches(3.2), Inches(3.6)
            )
            tf = detail_box.text_frame
            tf.text = detail
            tf.word_wrap = True
            p = tf.paragraphs[0]
            self._set_font(p.runs[0], 10, color=(50, 50, 50))

        self._add_footer(slide)

    def add_network_stats_slide(self, network_name, network_key):
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self._add_title(slide, network_name)
        subtitle = slide.shapes.add_textbox(Inches(1), Inches(1.2), Inches(14), Inches(0.4))
        tf = subtitle.text_frame
        tf.text = "Posts de {{period_label}}"
        p = tf.paragraphs[0]
        self._set_font(p.runs[0], 14, color=(110, 110, 110))

        metrics = [
            ("Posts", f"{{{{{network_key}.posts}}}}", None),
            ("Abonnes", f"{{{{{network_key}.followers}}}}", f"{{{{{network_key}.followers_delta_badge}}}}"),
            ("Impressions", f"{{{{{network_key}.impressions}}}}", f"{{{{{network_key}.impressions_delta_badge}}}}"),
            ("Interactions", f"{{{{{network_key}.interactions}}}}", f"{{{{{network_key}.interactions_delta_badge}}}}"),
            ("Portee", f"{{{{{network_key}.reach}}}}", f"{{{{{network_key}.reach_delta_badge}}}}"),
        ]
        start_x = 1.0
        start_y = 1.9
        box_w = 14.0
        box_h = 1.05
        gap_y = 0.2
        for idx, (label, value, badge) in enumerate(metrics):
            x = Inches(start_x)
            y = Inches(start_y + idx * (box_h + gap_y))
            box = slide.shapes.add_shape(
                MSO_SHAPE.ROUNDED_RECTANGLE, x, y, Inches(box_w), Inches(box_h)
            )
            box.fill.solid()
            box.fill.fore_color.rgb = RGBColor(*self.secondary_color)
            box.line.fill.background()

            label_box = slide.shapes.add_textbox(
                x + Inches(0.4), y + Inches(0.15), Inches(6.4), Inches(0.4)
            )
            tf = label_box.text_frame
            tf.text = label
            p = tf.paragraphs[0]
            self._set_font(p.runs[0], 12, color=(90, 90, 90))

            value_box = slide.shapes.add_textbox(
                x + Inches(0.4), y + Inches(0.45), Inches(8.0), Inches(0.7)
            )
            tf = value_box.text_frame
            tf.text = value
            p = tf.paragraphs[0]
            self._set_font(p.runs[0], 28, bold=True, color=self.primary_color)

            if badge:
                self._badge(slide, start_x + 10.1, start_y + idx * (box_h + gap_y) + 0.2, 3.2, 0.55, badge)

        self._add_footer(slide)

    def add_network_evolution_slide(self, network_name, metrics, network_key):
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self._add_title(slide, f"Evolution {network_name}")
        subtitle = slide.shapes.add_textbox(Inches(1), Inches(1.2), Inches(14), Inches(0.4))
        tf = subtitle.text_frame
        tf.text = "sur 12 mois"
        p = tf.paragraphs[0]
        self._set_font(p.runs[0], 14, color=(110, 110, 110))

        y_positions = [2.0, 4.3, 6.6]
        for (label, metric_key), y in zip(metrics, y_positions):
            label_box = slide.shapes.add_textbox(Inches(1.0), Inches(y - 0.15), Inches(3.5), Inches(0.4))
            tf = label_box.text_frame
            tf.text = label
            p = tf.paragraphs[0]
            self._set_font(p.runs[0], 14, bold=True, color=self.primary_color)

            start_x = 3.6
            total_w = 11.4
            gap = 0.15
            card_w = (total_w - gap * 13) / 12
            for idx in range(12):
                x = Inches(start_x + idx * (card_w + gap))
                card = slide.shapes.add_shape(
                    MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(y - 0.35), Inches(card_w), Inches(1.5)
                )
                card.fill.solid()
                card.fill.fore_color.rgb = RGBColor(*tint(self.secondary_color, 0.1))
                card.line.fill.background()

                month_box = slide.shapes.add_textbox(
                    x + Inches(0.05), Inches(y - 0.28), Inches(card_w - 0.1), Inches(0.3)
                )
                tf = month_box.text_frame
                tf.text = f"{{{{{network_key}.evo_month_{idx+1:02d}}}}}"
                p = tf.paragraphs[0]
                p.alignment = PP_ALIGN.CENTER
                self._set_font(p.runs[0], 8, bold=True, color=(90, 90, 90))

                value_box = slide.shapes.add_textbox(
                    x + Inches(0.05), Inches(y + 0.15), Inches(card_w - 0.1), Inches(0.8)
                )
                tf = value_box.text_frame
                tf.text = f"{{{{{network_key}.evo_{metric_key}_{idx+1:02d}}}}}"
                p = tf.paragraphs[0]
                p.alignment = PP_ALIGN.CENTER
                self._set_font(p.runs[0], 10, bold=True, color=(40, 40, 40))

        self._add_footer(slide)

    def add_top_posts_slide(self, networks):
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self._add_title(slide, "Top posts")
        subtitle = slide.shapes.add_textbox(Inches(1), Inches(1.2), Inches(14), Inches(0.4))
        tf = subtitle.text_frame
        tf.text = "sur la periode du {{period_label}}"
        p = tf.paragraphs[0]
        self._set_font(p.runs[0], 14, color=(110, 110, 110))

        if len(networks) == 1:
            cols = [1.5]
        else:
            cols = [1.0, 8.2]
        for idx, net in enumerate(networks[:2]):
            x = cols[idx]
            label_box = slide.shapes.add_textbox(Inches(x), Inches(1.8), Inches(6.5), Inches(0.4))
            tf = label_box.text_frame
            tf.text = net.capitalize()
            p = tf.paragraphs[0]
            self._set_font(p.runs[0], 14, bold=True, color=self.primary_color)

            name_box = slide.shapes.add_textbox(Inches(x), Inches(2.2), Inches(6.5), Inches(0.7))
            tf = name_box.text_frame
            tf.text = f"{{{{top_{net}.summary}}}}"
            p = tf.paragraphs[0]
            self._set_font(p.runs[0], 12, color=(70, 70, 70))

            image = slide.shapes.add_shape(
                MSO_SHAPE.RECTANGLE, Inches(x), Inches(2.8), Inches(6.5), Inches(3.3)
            )
            image.fill.solid()
            image.fill.fore_color.rgb = RGBColor(230, 230, 230)
            image.line.fill.background()
            image.name = f"TOP_POST_{net.upper()}_1"

            line_box = slide.shapes.add_textbox(Inches(x), Inches(6.15), Inches(6.5), Inches(0.6))
            tf = line_box.text_frame
            tf.text = f"{{{{top_{net}.line}}}}"
            p = tf.paragraphs[0]
            self._set_font(p.runs[0], 12, color=(50, 50, 50))

            url_box = slide.shapes.add_textbox(Inches(x), Inches(6.75), Inches(6.5), Inches(0.4))
            tf = url_box.text_frame
            tf.text = f"{{{{top_{net}.url}}}}"
            p = tf.paragraphs[0]
            self._set_font(p.runs[0], 10, color=(70, 70, 70))

        self._add_footer(slide)

    def add_ads_summary_slide(self):
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self._add_title(slide, "Campagnes Ads")

        stats = [
            ("{{ads.campaigns_count}}", "Campagnes diffusees", "{{ads.campaigns_text}}"),
            ("{{ads.spend}}", "Depenses", ""),
            ("{{ads.cpc}}", "Cout moyen par clic", ""),
        ]
        x_positions = [1.0, 6.0, 11.0]
        for i, (value, label, detail) in enumerate(stats):
            box = slide.shapes.add_shape(
                MSO_SHAPE.ROUNDED_RECTANGLE,
                Inches(x_positions[i]), Inches(2.0), Inches(4.0), Inches(5.2)
            )
            box.fill.solid()
            box.fill.fore_color.rgb = RGBColor(*self.secondary_color)
            box.line.fill.background()

            value_box = slide.shapes.add_textbox(
                Inches(x_positions[i] + 0.3), Inches(2.4), Inches(3.4), Inches(0.8)
            )
            tf = value_box.text_frame
            tf.text = value
            p = tf.paragraphs[0]
            self._set_font(p.runs[0], 28, bold=True, color=self.primary_color)

            label_box = slide.shapes.add_textbox(
                Inches(x_positions[i] + 0.3), Inches(3.1), Inches(3.4), Inches(0.5)
            )
            tf = label_box.text_frame
            tf.text = label
            p = tf.paragraphs[0]
            self._set_font(p.runs[0], 12, color=(90, 90, 90))

            detail_box = slide.shapes.add_textbox(
                Inches(x_positions[i] + 0.3), Inches(3.7), Inches(3.4), Inches(3.2)
            )
            tf = detail_box.text_frame
            detail_text = detail if detail else "—"
            tf.text = detail_text
            tf.word_wrap = True
            p = tf.paragraphs[0]
            self._set_font(p.runs[0], 11, color=(50, 50, 50))

        self._add_footer(slide)

    def add_ads_detail_slide(self):
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self._add_title(slide, "Campagnes Ads - Details")

        blocks = [
            ("{{ads.block_1_title}}", "{{ads.block_1_text}}"),
            ("{{ads.block_2_title}}", "{{ads.block_2_text}}"),
        ]
        x_positions = [1.0, 8.2]
        for i, (title, text) in enumerate(blocks):
            box = slide.shapes.add_shape(
                MSO_SHAPE.ROUNDED_RECTANGLE,
                Inches(x_positions[i]), Inches(2.0), Inches(6.8), Inches(5.2)
            )
            box.fill.solid()
            box.fill.fore_color.rgb = RGBColor(*self.secondary_color)
            box.line.fill.background()

            title_box = slide.shapes.add_textbox(
                Inches(x_positions[i] + 0.3), Inches(2.4), Inches(6.2), Inches(0.6)
            )
            tf = title_box.text_frame
            tf.text = title if title else "—"
            p = tf.paragraphs[0]
            self._set_font(p.runs[0], 14, bold=True, color=self.primary_color)

            text_box = slide.shapes.add_textbox(
                Inches(x_positions[i] + 0.3), Inches(3.2), Inches(6.2), Inches(3.8)
            )
            tf = text_box.text_frame
            tf.text = text if text else "—"
            tf.word_wrap = True
            p = tf.paragraphs[0]
            self._set_font(p.runs[0], 12, color=(50, 50, 50))

        self._add_footer(slide)

    def add_next_steps_slide(self, count):
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self._add_title(slide, "Prochaines etapes")
        for i in range(count):
            x = Inches(1.0 + i * 5.0)
            box = slide.shapes.add_shape(
                MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(2.0), Inches(4.5), Inches(4.5)
            )
            box.fill.solid()
            box.fill.fore_color.rgb = RGBColor(*self.secondary_color)
            box.line.fill.background()

            title_box = slide.shapes.add_textbox(x + Inches(0.3), Inches(2.3), Inches(3.9), Inches(0.6))
            tf = title_box.text_frame
            tf.text = f"{{{{next_step_{i+1}.title}}}}"
            p = tf.paragraphs[0]
            self._set_font(p.runs[0], 14, bold=True, color=self.primary_color)

            text_box = slide.shapes.add_textbox(x + Inches(0.3), Inches(3.1), Inches(3.9), Inches(3.0))
            tf = text_box.text_frame
            tf.text = f"{{{{next_step_{i+1}.text}}}}"
            tf.word_wrap = True
            p = tf.paragraphs[0]
            self._set_font(p.runs[0], 12, color=(50, 50, 50))

        self._add_footer(slide)

    def add_thanks_slide(self):
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        title_box = slide.shapes.add_textbox(Inches(1), Inches(3.5), Inches(14), Inches(1))
        tf = title_box.text_frame
        tf.text = "MERCI !"
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        self._set_font(p.runs[0], 40, bold=True, color=self.primary_color)
        self._add_footer(slide)

    def add_lnh_objectives_slide(self):
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self._add_title(slide, "Objectifs annuels")

        subtitle = slide.shapes.add_textbox(Inches(1), Inches(1.2), Inches(14), Inches(0.4))
        tf = subtitle.text_frame
        tf.text = "Suivi automatique a partir des statistiques Vista Social"
        p = tf.paragraphs[0]
        self._set_font(p.runs[0], 12, color=(110, 110, 110))

        g1 = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.0), Inches(1.9), Inches(7.2), Inches(1.5))
        g1.fill.solid(); g1.fill.fore_color.rgb = RGBColor(*self.secondary_color); g1.line.fill.background()
        g2 = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.1), Inches(1.9), Inches(7.2), Inches(1.5))
        g2.fill.solid(); g2.fill.fore_color.rgb = RGBColor(*self.secondary_color); g2.line.fill.background()

        def progress_bar(x, y, width, bar_name, bar_tag):
            bar_bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(width), Inches(0.14))
            bar_bg.fill.solid(); bar_bg.fill.fore_color.rgb = RGBColor(220, 220, 220); bar_bg.line.fill.background()
            bar_fg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(width), Inches(0.14))
            bar_fg.fill.solid(); bar_fg.fill.fore_color.rgb = RGBColor(*self.primary_color); bar_fg.line.fill.background()
            bar_fg.name = bar_name
            tf = bar_fg.text_frame
            tf.text = bar_tag
            p = tf.paragraphs[0]
            if p.runs:
                self._set_font(p.runs[0], 1, color=self.primary_color)

        for box, title, cur, target, pct, bar in [
            (g1, "Impressions globales", "{{lnh.global.impressions.cur}}", "{{lnh.global.impressions.target}}", "{{lnh.global.impressions.pct}}", "{{lnh.global.impressions.bar}}"),
            (g2, "Abonnes globaux", "{{lnh.global.followers.cur}}", "{{lnh.global.followers.target}}", "{{lnh.global.followers.pct}}", "{{lnh.global.followers.bar}}"),
        ]:
            tb = slide.shapes.add_textbox(box.left + Inches(0.3), box.top + Inches(0.2), Inches(6.5), Inches(0.4))
            tf = tb.text_frame; tf.text = title; p = tf.paragraphs[0]; self._set_font(p.runs[0], 12, color=(90, 90, 90))
            vb = slide.shapes.add_textbox(box.left + Inches(0.3), box.top + Inches(0.6), Inches(6.5), Inches(0.6))
            tf = vb.text_frame; tf.text = f"{cur} / {target}"; p = tf.paragraphs[0]; self._set_font(p.runs[0], 18, bold=True, color=self.primary_color)
            pb = slide.shapes.add_textbox(box.left + Inches(5.4), box.top + Inches(0.2), Inches(1.2), Inches(0.5))
            tf = pb.text_frame; tf.text = pct; p = tf.paragraphs[0]; p.alignment = PP_ALIGN.RIGHT; self._set_font(p.runs[0], 12, bold=True, color=(50, 50, 50))
            progress_bar((box.left / 914400) + 0.3, (box.top / 914400) + 1.08, 2.4, bar.replace("{{", "").replace("}}", ""), bar)

        rows = [
            ("TikTok", "tiktok"),
            ("Instagram", "instagram"),
            ("Facebook", "facebook"),
            ("X", "twitter"),
            ("YouTube", "youtube"),
        ]
        start_y = 3.8
        for i, (label, key) in enumerate(rows):
            y = Inches(start_y + i * 0.95)
            row = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.0), y, Inches(14.3), Inches(0.8))
            row.fill.solid(); row.fill.fore_color.rgb = RGBColor(*tint(self.secondary_color, 0.05)); row.line.fill.background()
            name = slide.shapes.add_textbox(Inches(1.3), y + Inches(0.15), Inches(2.0), Inches(0.5))
            tf = name.text_frame; tf.text = label; p = tf.paragraphs[0]; self._set_font(p.runs[0], 12, bold=True, color=self.primary_color)
            if key == "twitter":
                metrics = [
                    ("Interactions", f"{{{{lnh.{key}.interactions.cur}}}}", f"{{{{lnh.{key}.interactions.target}}}}", f"{{{{lnh.{key}.interactions.pct}}}}", f"lnh.{key}.interactions.bar"),
                    ("Impressions", f"{{{{lnh.{key}.impressions.cur}}}}", f"{{{{lnh.{key}.impressions.target}}}}", f"{{{{lnh.{key}.impressions.pct}}}}", f"lnh.{key}.impressions.bar"),
                ]
            else:
                metrics = [
                    ("Followers", f"{{{{lnh.{key}.followers.cur}}}}", f"{{{{lnh.{key}.followers.target}}}}", f"{{{{lnh.{key}.followers.pct}}}}", f"lnh.{key}.followers.bar"),
                    ("Interactions", f"{{{{lnh.{key}.interactions.cur}}}}", f"{{{{lnh.{key}.interactions.target}}}}", f"{{{{lnh.{key}.interactions.pct}}}}", f"lnh.{key}.interactions.bar"),
                    ("Impressions", f"{{{{lnh.{key}.impressions.cur}}}}", f"{{{{lnh.{key}.impressions.target}}}}", f"{{{{lnh.{key}.impressions.pct}}}}", f"lnh.{key}.impressions.bar"),
                ]
            for j, (mname, cur, target, pct, bar_name) in enumerate(metrics):
                x = Inches(3.6 + j * 3.6)
                t = slide.shapes.add_textbox(x, y + Inches(0.1), Inches(3.4), Inches(0.35))
                tf = t.text_frame
                tf.text = f"{mname}: {cur} / {target}"
                p = tf.paragraphs[0]
                self._set_font(p.runs[0], 10, color=(60, 60, 60))
                pct_box = slide.shapes.add_textbox(x, y + Inches(0.42), Inches(3.4), Inches(0.25))
                tf = pct_box.text_frame
                tf.text = pct
                p = tf.paragraphs[0]
                p.alignment = PP_ALIGN.RIGHT
                self._set_font(p.runs[0], 9, bold=True, color=(60, 60, 60))
                progress_bar((x / 914400), (y / 914400) + 0.56, 2.8, bar_name, pct)

        self._add_footer(slide)


def build_for_client(cfg):
    builder = TemplateBuilder(cfg["label"], cfg.get("primary_color", "#0D6EFD"))
    builder.add_cover_slide()
    builder.add_summary_slide()

    if cfg.get("needs_content_stats") and cfg.get("content_stats_first"):
        builder.add_content_stats_slide()
        builder.add_global_stats_slide()
    else:
        builder.add_global_stats_slide()
        if cfg.get("needs_content_stats"):
            builder.add_content_stats_slide()

    for net in cfg["networks"]:
        builder.add_network_stats_slide(net.capitalize(), net)
        if cfg.get("slug") == "ligue-nationale-de-handball":
            metrics = [
                ("Impressions", "impressions"),
                ("Interactions", "interactions"),
            ]
        else:
            metrics = [
                ("Abonnes", "followers"),
                ("Impressions", "impressions"),
                ("Interactions", "interactions"),
            ]
        builder.add_network_evolution_slide(net.capitalize(), metrics, net)

    if cfg.get("slug") == "ligue-nationale-de-handball":
        builder.add_lnh_objectives_slide()

    if cfg.get("slug") == "betclic-remontada-padel":
        builder.add_ads_summary_slide()
        builder.add_ads_detail_slide()

    if cfg.get("top_posts"):
        builder.add_top_posts_slide(cfg["top_posts"])

    builder.add_next_steps_slide(cfg.get("next_steps_count", 3))
    builder.add_thanks_slide()
    return builder.prs


def main():
    config_dir = "engine/clients"
    for name in os.listdir(config_dir):
        if not name.endswith(".json"):
            continue
        with open(os.path.join(config_dir, name), "r", encoding="utf-8") as f:
            cfg = json.load(f)
        prs = build_for_client(cfg)
        out_path = cfg["template"]
        prs.save(out_path)
        print(f"Template regenere: {out_path}")


if __name__ == "__main__":
    main()
