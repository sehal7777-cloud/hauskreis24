"""Gemeinsame Lesefunktion für neueste und archivierte Wirtschaftspläne."""
def all_plans(general):
    if not general:return []
    by_year={}
    for item in general.get('plan_archive',[]):
        plan=item.get('plan',item)
        if plan.get('year') is not None:by_year[plan['year']]=plan
    if general.get('plan',{}).get('year') is not None:by_year[general['plan']['year']]=general['plan']
    return [by_year[y] for y in sorted(by_year,reverse=True)]

def get_plan(general,year):return next((p for p in all_plans(general) if p['year']==year),None)
