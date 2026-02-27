"""
Generate sample claims data for dashboard testing.
"""

import random
from datetime import datetime, timedelta
from app.models.db import Claim, ClaimMetric, init_db, ClaimStatusEnum, ClaimPriority
from app.config.settings import config

# Sample claim types and details
CLAIM_TYPES = ['medical', 'auto', 'property', 'liability', 'disability']
CUSTOMERS = [f'CUST-{i:05d}' for i in range(1, 51)]


def generate_sample_claims(count: int = 500):
    """Generate sample claims."""
    engine, SessionLocal = init_db(config.database.url)
    session = SessionLocal()
    
    try:
        # Clear existing claims
        session.query(Claim).delete()
        session.commit()
        
        print(f"Generating {count} sample claims...")
        
        statuses = list(ClaimStatusEnum)
        priorities = list(ClaimPriority)
        
        for i in range(count):
            # Create claim
            submitted_date = datetime.utcnow() - timedelta(days=random.randint(0, 180))
            status = random.choice(statuses)
            
            # Determine resolution date if claimed is resolved
            resolution_date = None
            if status in [ClaimStatusEnum.APPROVED, ClaimStatusEnum.REJECTED, ClaimStatusEnum.PAID]:
                resolution_date = submitted_date + timedelta(days=random.randint(1, 60))
            
            claim = Claim(
                claim_id=f'CLM-2024-{i:06d}',
                claim_amount=round(random.uniform(500, 50000), 2),
                status=status,
                priority=random.choice(priorities),
                customer_id=random.choice(CUSTOMERS),
                claim_type=random.choice(CLAIM_TYPES),
                description=f'Sample claim for {random.choice(["injury", "damage", "loss", "accident"])}',
                submitted_date=submitted_date,
                resolution_date=resolution_date,
                assigned_to=random.choice(['alice', 'bob', 'charlie', 'diana', 'evan']),
                processing_days=int((resolution_date - submitted_date).days) if resolution_date else None,
                approved_amount=round(random.uniform(200, 45000), 2) if status != ClaimStatusEnum.REJECTED else 0,
                paid_amount=round(random.uniform(100, 45000), 2) if status == ClaimStatusEnum.PAID else 0
            )
            
            session.add(claim)
            
            if (i + 1) % 100 == 0:
                session.commit()
                print(f"  Created {i + 1} claims...")
        
        session.commit()
        print(f"✓ Generated {count} claims successfully")
        
    except Exception as e:
        print(f"Error generating claims: {e}")
        session.rollback()
    finally:
        session.close()


if __name__ == '__main__':
    generate_sample_claims(500)
