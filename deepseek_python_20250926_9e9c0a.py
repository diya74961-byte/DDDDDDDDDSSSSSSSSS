import streamlit as st
import pandas as pd
import hashlib
import json
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="Blockchain Supply Chain Tracker",
    page_icon="🔗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #2e86ab;
        margin-bottom: 1rem;
    }
    .block-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        border-left: 5px solid #1f77b4;
    }
    .success-message {
        background-color: #d4edda;
        color: #155724;
        padding: 1rem;
        border-radius: 5px;
        border: 1px solid #c3e6cb;
    }
</style>
""", unsafe_allow_html=True)

class Block:
    def __init__(self, index, timestamp, data, previous_hash):
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        block_string = json.dumps({
            "index": self.index,
            "timestamp": str(self.timestamp),
            "data": self.data,
            "previous_hash": self.previous_hash
        }, sort_keys=True).encode()
        return hashlib.sha256(block_string).hexdigest()

class Blockchain:
    def __init__(self):
        self.chain = [self.create_genesis_block()]
        
    def create_genesis_block(self):
        return Block(0, datetime.now(), {
            "role": "Genesis",
            "product_id": "0",
            "product_name": "Genesis Product",
            "customer_name": "System",
            "customer_id": "0",
            "amount": "0.00",
            "location": "Origin",
            "action": "Blockchain Initialized",
            "status": "COMPLETED"
        }, "0")
    
    def get_latest_block(self):
        return self.chain[-1]
    
    def add_block(self, new_data):
        new_block = Block(
            len(self.chain),
            datetime.now(),
            new_data,
            self.get_latest_block().hash
        )
        self.chain.append(new_block)
        return new_block
    
    def is_chain_valid(self):
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i-1]
            
            if current_block.hash != current_block.calculate_hash():
                return False
            if current_block.previous_hash != previous_block.hash:
                return False
        return True
    
    def get_product_history(self, product_id):
        history = []
        for block in self.chain[1:]:  # Skip genesis block
            if block.data.get("product_id") == product_id:
                history.append(block)
        return history

# Initialize blockchain in session state
if 'blockchain' not in st.session_state:
    st.session_state.blockchain = Blockchain()

# Sample customer database
CUSTOMERS = {
    "CUST001": {"name": "John Smith", "email": "john@email.com", "type": "Retail"},
    "CUST002": {"name": "Emma Wilson", "email": "emma@email.com", "type": "Wholesale"},
    "CUST003": {"name": "Mike Johnson", "email": "mike@email.com", "type": "Retail"},
    "CUST004": {"name": "Sarah Davis", "email": "sarah@email.com", "type": "Distributor"},
    "CUST005": {"name": "David Brown", "email": "david@email.com", "type": "Retail"}
}

# Main app header
st.markdown('<div class="main-header">🔗 Blockchain Supply Chain Tracker</div>', unsafe_allow_html=True)
st.markdown("### Track products from Farm to Customer with complete transparency")

# Sidebar
st.sidebar.image("https://streamlit.io/images/brand/streamlit-mark-color.png", width=100)
st.sidebar.title("🔧 Navigation")
menu = st.sidebar.selectbox("Choose Action", 
                           ["🏠 Dashboard", "📝 Add Transaction", "🔍 Track Product", "⛓️ View Blockchain", "ℹ️ System Info"])

# Dashboard
if menu == "🏠 Dashboard":
    st.markdown('<div class="sub-header">📊 Dashboard Overview</div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Blocks", len(st.session_state.blockchain.chain))
    
    with col2:
        is_valid = st.session_state.blockchain.is_chain_valid()
        st.metric("Chain Status", "✅ Valid" if is_valid else "❌ Invalid")
    
    with col3:
        # Count unique products
        products = set()
        for block in st.session_state.blockchain.chain[1:]:
            products.add(block.data.get("product_id", ""))
        st.metric("Tracked Products", len(products))
    
    with col4:
        st.metric("Total Customers", len(CUSTOMERS))
    
    st.markdown("---")
    
    # Quick actions
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🚀 Quick Actions")
        if st.button("Add Sample Data", type="primary"):
            sample_data = [
                {
                    "role": "Farmer", "product_id": "MANGO001", "product_name": "Organic Mangoes",
                    "customer_name": "Emma Wilson", "customer_id": "CUST002", "amount": "$0.00",
                    "location": "California Farm", "action": "Harvested fresh mangoes", "status": "COMPLETED"
                },
                {
                    "role": "Wholesaler", "product_id": "MANGO001", "product_name": "Organic Mangoes",
                    "customer_name": "Mike Johnson", "customer_id": "CUST003", "amount": "$250.00",
                    "location": "LA Distribution Center", "action": "Bulk purchase", "status": "COMPLETED"
                },
                {
                    "role": "Retailer", "product_id": "MANGO001", "product_name": "Organic Mangoes",
                    "customer_name": "John Smith", "customer_id": "CUST001", "amount": "$350.00",
                    "location": "Supermarket", "action": "Store delivery", "status": "COMPLETED"
                }
            ]
            for data in sample_data:
                st.session_state.blockchain.add_block(data)
            st.success("✅ Sample data added! Track 'MANGO001' to see the supply chain.")
    
    with col2:
        st.subheader("🔍 Track Product")
        product_id = st.text_input("Enter Product ID", key="dashboard_track")
        if st.button("Track Now", key="dashboard_track_btn"):
            if product_id:
                st.session_state.menu = "🔍 Track Product"
                st.session_state.track_product_id = product_id
                st.rerun()
            else:
                st.error("Please enter a Product ID")

# Add Transaction
elif menu == "📝 Add Transaction":
    st.markdown('<div class="sub-header">📝 Add Supply Chain Transaction</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Product & Transaction Details")
        role = st.selectbox("Supply Chain Role", 
                           ["Farmer", "Wholesaler", "Distributor", "Retailer", "Customer"])
        
        product_id = st.text_input("Product ID*", placeholder="e.g., MANGO001", key="product_id")
        product_name = st.text_input("Product Name*", placeholder="e.g., Organic Mangoes")
        amount = st.number_input("Transaction Amount ($)*", min_value=0.0, format="%.2f", value=0.0)
        location = st.text_input("Current Location*", placeholder="e.g., California Farm")
        action = st.text_area("Action Description*", placeholder="e.g., Harvested, Shipped, Delivered")
    
    with col2:
        st.subheader("Customer & Additional Details")
        customer_id = st.selectbox("Customer ID*", list(CUSTOMERS.keys()))
        customer_name = st.text_input("Customer Name*", value=CUSTOMERS[customer_id]["name"])
        
        # Customer info card
        st.info(f"""
        **Customer Details:**
        - Name: {CUSTOMERS[customer_id]['name']}
        - Email: {CUSTOMERS[customer_id]['email']}
        - Type: {CUSTOMERS[customer_id]['type']}
        """)
        
        # Role-specific fields
        if role == "Farmer":
            harvest_date = st.date_input("Harvest Date")
        elif role == "Customer":
            delivery_date = st.date_input("Delivery Date")
            rating = st.slider("Customer Satisfaction Rating", 1, 5, 5)
        
        status = st.selectbox("Transaction Status", ["PENDING", "IN_PROGRESS", "COMPLETED"])
    
    st.markdown("---")
    
    if st.button("✅ Add Transaction to Blockchain", type="primary", use_container_width=True):
        if all([product_id, product_name, location, action]):
            transaction_data = {
                "role": role,
                "product_id": product_id,
                "product_name": product_name,
                "customer_name": customer_name,
                "customer_id": customer_id,
                "amount": f"${amount:.2f}",
                "location": location,
                "action": action,
                "status": status,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            new_block = st.session_state.blockchain.add_block(transaction_data)
            
            st.markdown('<div class="success-message">✅ Transaction successfully added to blockchain!</div>', unsafe_allow_html=True)
            
            # Show transaction summary
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("📄 Transaction Summary")
                st.json(transaction_data)
            with col2:
                st.subheader("🔗 Block Details")
                st.write(f"**Block Index:** `{new_block.index}`")
                st.write(f"**Block Hash:** `{new_block.hash[:30]}...`")
                st.write(f"**Previous Hash:** `{new_block.previous_hash[:30]}...`")
                st.write(f"**Timestamp:** {new_block.timestamp}")
        else:
            st.error("❌ Please fill all required fields (*)")

# Track Product
elif menu == "🔍 Track Product":
    st.markdown('<div class="sub-header">🔍 Track Product Journey</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([3, 1])
    with col1:
        product_id_search = st.text_input("Enter Product ID to Track", 
                                         placeholder="e.g., MANGO001",
                                         value=getattr(st.session_state, 'track_product_id', ''))
    with col2:
        st.write("")
        st.write("")
        track_btn = st.button("🔍 Track Product", type="primary", use_container_width=True)
    
    if track_btn and product_id_search:
        product_history = st.session_state.blockchain.get_product_history(product_id_search)
        
        if product_history:
            st.success(f"📊 Found {len(product_history)} transactions for **{product_id_search}**")
            
            # Create detailed summary table
            summary_data = []
            for block in product_history:
                summary_data.append({
                    "Block #": block.index,
                    "Timestamp": block.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
                    "Role": block.data["role"],
                    "Customer": f"{block.data['customer_name']} ({block.data['customer_id']})",
                    "Amount": block.data["amount"],
                    "Location": block.data["location"],
                    "Action": block.data["action"],
                    "Status": block.data.get("status", "N/A")
                })
            
            df = pd.DataFrame(summary_data)
            st.subheader("📋 Transaction Summary Table")
            st.dataframe(df, use_container_width=True)
            
            # Display beautiful timeline
            st.subheader("🕒 Supply Chain Journey Timeline")
            for i, block in enumerate(product_history):
                with st.container():
                    st.markdown(f'<div class="block-card">', unsafe_allow_html=True)
                    col1, col2 = st.columns([1, 4])
                    with col1:
                        st.success(f"Step {i+1}")
                        st.write(f"**{block.data['role']}**")
                    with col2:
                        st.write(f"**📅 {block.timestamp.strftime('%Y-%m-%d %H:%M:%S')}**")
                        st.write(f"**👤 Customer:** {block.data['customer_name']} ({block.data['customer_id']})")
                        st.write(f"**💰 Amount:** {block.data['amount']} | **📍 Location:** {block.data['location']}")
                        st.write(f"**📝 Action:** {block.data['action']}")
                        st.write(f"**🔄 Status:** {block.data.get('status', 'N/A')}")
                        st.write(f"**🔗 Block Hash:** `{block.hash[:25]}...`")
                    st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.error(f"❌ No transactions found for Product ID: **{product_id_search}**")
    elif track_btn:
        st.error("❌ Please enter a Product ID to track")

# View Blockchain
elif menu == "⛓️ View Blockchain":
    st.markdown('<div class="sub-header">⛓️ Blockchain Explorer</div>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([2, 1, 1])
    with col2:
        if st.button("Validate Blockchain", type="primary"):
            is_valid = st.session_state.blockchain.is_chain_valid()
            if is_valid:
                st.success("✅ Blockchain is valid and secure!")
            else:
                st.error("❌ Blockchain integrity compromised!")
    with col3:
        st.metric("Total Blocks", len(st.session_state.blockchain.chain))
    
    st.markdown("---")
    
    # Display all blocks
    for block in st.session_state.blockchain.chain:
        with st.expander(f"Block #{block.index} | {block.data.get('role', 'Genesis')} | {block.timestamp.strftime('%Y-%m-%d %H:%M:%S')}"):
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("Block Data")
                st.json(block.data)
            with col2:
                st.subheader("Block Metadata")
                st.write(f"**Index:** {block.index}")
                st.write(f"**Timestamp:** {block.timestamp}")
                st.write(f"**Previous Hash:** `{block.previous_hash[:30]}...`")
                st.write(f"**Block Hash:** `{block.hash[:30]}...`")
                st.write(f"**Hash Algorithm:** SHA-256")

# System Info
elif menu == "ℹ️ System Info":
    st.markdown('<div class="sub-header">ℹ️ System Information</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🎯 Case Study: Walmart & IBM")
        st.info("""
        **2018 Mango Tracking Case Study:**
        - 🕒 Traditional tracking: **7 days**
        - ⚡ Blockchain tracking: **2.2 seconds**
        - 🚀 **99.9% faster** traceability
        - ✅ Enhanced food safety
        """)
        
        st.subheader("🔗 How Blockchain Works")
        st.write("""
        1. **Farmer**: Creates initial product record
        2. **Wholesaler**: Logs purchase transaction
        3. **Distributor**: Records shipping details
        4. **Retailer**: Updates store arrival
        5. **Customer**: Final purchase completion
        
        Each step creates an **immutable blockchain record**.
        """)
    
    with col2:
        st.subheader("📊 System Statistics")
        col21, col22 = st.columns(2)
        with col21:
            st.metric("Total Blocks", len(st.session_state.blockchain.chain))
            st.metric("Active Products", len(set(
                block.data.get("product_id") for block in st.session_state.blockchain.chain[1:]
                if block.data.get("product_id")
            )))
        with col22:
            is_valid = st.session_state.blockchain.is_chain_valid()
            st.metric("Chain Status", "Valid" if is_valid else "Invalid")
            st.metric("Total Customers", len(CUSTOMERS))
        
        st.subheader("👥 Customer Database")
        customer_df = pd.DataFrame.from_dict(CUSTOMERS, orient='index')
        st.dataframe(customer_df, use_container_width=True)

# Footer
st.sidebar.markdown("---")
st.sidebar.info("""
**🔗 Blockchain Benefits:**
- Immutable records
- Complete transparency
- Real-time tracking
- Enhanced trust
- Fraud prevention
""")

st.sidebar.markdown("---")
st.sidebar.subheader("💡 Quick Guide")
st.sidebar.write("1. **Add Sample Data** first")
st.sidebar.write("2. **Track MANGO001** to see demo")
st.sidebar.write("3. **Add your own** transactions")
st.sidebar.write("4. **View blockchain** for details")

# Add sample data button in sidebar
if st.sidebar.button("🔄 Add Sample Data", use_container_width=True):
    sample_data = [
        {
            "role": "Farmer", "product_id": "MANGO001", "product_name": "Organic Mangoes",
            "customer_name": "Emma Wilson", "customer_id": "CUST002", "amount": "$0.00",
            "location": "California Farm", "action": "Harvested fresh mangoes", "status": "COMPLETED"
        },
        {
            "role": "Wholesaler", "product_id": "MANGO001", "product_name": "Organic Mangoes",
            "customer_name": "Mike Johnson", "customer_id": "CUST003", "amount": "$250.00",
            "location": "LA Distribution Center", "action": "Bulk purchase", "status": "COMPLETED"
        },
        {
            "role": "Retailer", "product_id": "MANGO001", "product_name": "Organic Mangoes",
            "customer_name": "John Smith", "customer_id": "CUST001", "amount": "$350.00",
            "location": "Supermarket", "action": "Store delivery", "status": "COMPLETED"
        }
    ]
    for data in sample_data:
        st.session_state.blockchain.add_block(data)
    st.sidebar.success("Sample data added!")