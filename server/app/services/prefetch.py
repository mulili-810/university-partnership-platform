from sqlalchemy import select
from ..models import SysUser, Organization, AchievementAuthor
def prefetch(db, items):
    users=set(); orgs=set(); achievements=[]
    for x in items:
        if hasattr(x,'publish_user_id'): users.add(x.publish_user_id)
        if hasattr(x,'organization_id'): orgs.add(x.organization_id)
        if x.__class__.__name__=='ResearchAchievement': achievements.append(x.id)
    authors=[]
    if achievements:
        authors=db.query(AchievementAuthor).filter(AchievementAuthor.achievement_id.in_(achievements)).order_by(AchievementAuthor.author_order).all()
        users.update(a.user_id for a in authors)
    # Strong references keep the identity map populated for serializers.
    db.info['prefetch']=(db.query(SysUser).filter(SysUser.id.in_(users)).all() if users else [],
        db.query(Organization).filter(Organization.id.in_(orgs)).all() if orgs else [])
    db.info['author_cache']={i:[a for a in authors if a.achievement_id==i] for i in achievements}
