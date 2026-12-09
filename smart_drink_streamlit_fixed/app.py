import streamlit as st
import pandas as pd
import plotly.express as px
from preprocessing import load_data
from recommender import ContentModel,MOODS
from collaborative import CollaborativeModel
from hybrid import combine
from evaluation import evaluate
st.set_page_config(page_title='Smart Drink | Khuyến nghị đồ uống',page_icon='☕',layout='wide')
st.markdown('''<style>.block-container{max-width:1200px;padding-top:2rem} [data-testid="stMetric"]{background:#edf6ef;border-radius:14px;padding:16px;color:#17452e} [data-testid="stMetricLabel"],[data-testid="stMetricValue"]{color:#17452e} .hero{background:#164d35;color:white;padding:30px;border-radius:20px;margin-bottom:20px}.hero h1{color:white;margin:0}</style>''',unsafe_allow_html=True)
@st.cache_data
def data(): return load_data()
@st.cache_resource
def models(d,t): return ContentModel(d),CollaborativeModel(t,d.item)
@st.cache_data
def report(d,u,t,k,a): return evaluate(d,u,t,k,a)
try:
    d,u,t=data()
except Exception as exc:
    st.error(f'Không thể đọc dữ liệu Excel: {exc}')
    st.info('Kiểm tra data/drinks.xlsx và requirements.txt trên GitHub. Ứng dụng này đọc Excel bằng openpyxl, không đọc CSV.')
    st.stop()
cb,cf=models(d,t); joined=t.merge(d,on='item').merge(u[['user','segment']],on='user')
with st.sidebar:
    st.title('☕ Smart Drink'); st.caption('Hệ khuyến nghị cá nhân hóa')
    page=st.radio('Điều hướng',['Trang chủ','Khuyến nghị','Người dùng','Danh sách đồ uống','Phân tích dữ liệu','Đánh giá mô hình'])
    st.divider(); st.caption('Dataset đồ uống Việt Nam • 3 mô hình')
def cards():
    for col,label,val in zip(st.columns(4),['Đồ uống','Người dùng','Tương tác','Rating trung bình'],[len(d),len(u),len(t),f'{t.rating.mean():.2f}/5']): col.metric(label,val)
def chart(fig): st.plotly_chart(fig,use_container_width=True)
if page=='Trang chủ':
    st.markdown('<div class="hero"><h1>Đồ uống dành riêng cho bạn</h1><p>Khám phá khẩu vị qua dữ liệu, sở thích và ngữ cảnh.</p></div>',unsafe_allow_html=True); cards()
    for col,title,desc in zip(st.columns(3),['Content-Based','Collaborative','Hybrid'],['So khớp đặc trưng bằng Cosine Similarity.','Dự đoán rating từ người dùng tương đồng.','Kết hợp điểm hai mô hình.']):
        with col: st.subheader(title); st.write(desc)
    st.info('Chọn Khuyến nghị ở thanh bên để bắt đầu. Tâm trạng được ánh xạ theo quy tắc giả định, không phải tác dụng sức khỏe.')
    chart(px.bar(joined.groupby('name').size().reset_index(name='Tương tác').sort_values('Tương tác'),x='Tương tác',y='name',orientation='h',title='Độ phổ biến đồ uống'))
elif page=='Khuyến nghị':
    st.title('Gợi ý đồ uống cá nhân hóa'); user=st.selectbox('Hồ sơ',['Khách mới']+u.user.tolist()); p=u.set_index('user').loc[user].to_dict() if user!='Khách mới' else dict(sweet=3,caffeine=50,budget=50000,period='Chiều')
    a,b,c=st.columns(3)
    with a:
        mood=st.selectbox('Tâm trạng',list(MOODS)); sweet=st.slider('Độ ngọt mong muốn',1,5,int(p['sweet']),key=f's{user}'); caffeine=st.slider('Caffeine mong muốn (mg)',0,200,int(p['caffeine']),key=f'c{user}')
    with b:
        budget=st.number_input('Ngân sách tối đa (VNĐ)',min_value=0,value=int(p['budget']),step=1000,key=f'b{user}'); limit=st.slider('Caffeine tối đa (mg)',0,200,200); cal=st.slider('Calories mong muốn',0,400,150)
    with c:
        period=st.selectbox('Khung giờ',['Sáng','Trưa','Chiều','Tối'],index=['Sáng','Trưa','Chiều','Tối'].index(p['period'])); category=st.selectbox('Loại đồ uống',['Tất cả']+sorted(d.category.unique())); flavor=st.selectbox('Đồ uống có hương vị yêu thích',['Không chọn']+d.item.tolist(),format_func=lambda i: d.set_index('item').loc[i,'name'] if i in d.item.values else i)
    method=st.radio('Thuật toán',['Hybrid','Content-Based','Collaborative'],horizontal=True); alpha=st.slider('Trọng số Content-Based',0.,1.,.6,.05); k=st.slider('Số gợi ý',1,10,5)
    profile=dict(sweet=sweet,caffeine=caffeine,budget=budget,period=period); h=t[t.user==user]; x=cb.score(profile,h,mood,None if category=='Tất cả' else category,cal,flavor); y=cf.score(user); z=combine(x,y,alpha)
    if user=='Khách mới': st.caption('Khách mới: Collaborative dùng điểm phổ biến trung bình; Hybrid ưu tiên Content-Based.')
    score={'Content-Based':x,'Collaborative':y,'Hybrid':x if user=='Khách mới' else z}[method]
    eligible=d[(d.price<=budget)&(d.caffeine<=limit)]; eligible=eligible if category=='Tất cả' else eligible[eligible.category==category]
    result=eligible.assign(score=eligible.item.map(score),content=eligible.item.map(x),collab=eligible.item.map(y)).sort_values('score',ascending=False).head(k)
    if result.empty: st.warning('Không có đồ uống phù hợp bộ lọc. Hãy tăng ngân sách hoặc thay đổi giới hạn.')
    for i,r in enumerate(result.itertuples(),1):
        with st.container(border=True):
            l,m,n=st.columns([3,2,1]); l.subheader(f'{i}. {r.name}'); l.write(r.flavor); m.write(f'{r.price:,} VNĐ · {r.caffeine} mg caffeine · {r.calories} kcal'); m.caption(f'Độ ngọt {r.sweet}/5 · {r.period}'); n.metric('Điểm phù hợp',f'{r.score:.1%}'); st.progress(float(r.score)); st.caption(f'Content-Based: {r.content:.3f} | Collaborative: {r.collab:.3f}. Đạt giới hạn giá và caffeine đã chọn.')
    st.caption('Điểm phù hợp không phải xác suất. Tâm trạng ảnh hưởng Content-Based; Collaborative dựa trên lịch sử rating.')
    st.download_button('Tải kết quả CSV',result.to_csv(index=False).encode('utf-8-sig'),'goi_y.csv','text/csv')
elif page=='Người dùng':
    st.title('Hồ sơ người dùng'); user=st.selectbox('Mã người dùng',u.user); p=u[u.user==user].iloc[0]; st.write(f"**{p.segment}** · Tuổi {p.age} · Khung giờ {p.period}")
    for col,label,val in zip(st.columns(3),['Độ ngọt','Dung nạp caffeine','Ngân sách TB'],[p.sweet,f'{p.caffeine} mg',f'{p.budget:,} VNĐ']): col.metric(label,val)
    st.dataframe(joined[joined.user==user][['time','name','rating','liked','period_x']],hide_index=True,use_container_width=True); st.caption('period_x: khung giờ tương tác; liked: lượt thích (0/1).')
elif page=='Danh sách đồ uống':
    st.title('Danh mục đồ uống'); cat=st.multiselect('Danh mục',sorted(d.category.unique())); q=st.text_input('Tìm tên đồ uống'); view=d[d.name.str.contains(q,case=False,regex=False)]; view=view[view.category.isin(cat)] if cat else view
    st.dataframe(view.rename(columns=dict(item='Mã',name='Tên',category='Loại',flavor='Hương vị',sweet='Độ ngọt',caffeine='Caffeine (mg)',calories='Calories',price='Giá (VNĐ)',period='Khung giờ')),hide_index=True,use_container_width=True)
    chart(px.scatter(view,x='caffeine',y='calories',color='category',hover_name='name',size='price',title='Caffeine và năng lượng'))
elif page=='Phân tích dữ liệu':
    st.title('Phân tích dữ liệu'); cards(); a,b=st.columns(2)
    with a: chart(px.bar(joined.groupby('category').size().reset_index(name='Lượt tương tác'),x='category',y='Lượt tương tác',title='Tương tác theo danh mục')); chart(px.histogram(t,x='rating',title='Phân bố rating'))
    with b: chart(px.pie(u,names='segment',title='Phân khúc người dùng')); chart(px.bar(t.groupby('period').size().reset_index(name='Lượt tương tác'),x='period',y='Lượt tương tác',title='Khung giờ tương tác'))
    chart(px.imshow(d[['sweet','caffeine','calories','price']].corr(),text_auto='.2f',title='Tương quan đặc trưng'))
    st.caption('Lượt tương tác không đồng nghĩa doanh thu hoặc giao dịch mua hàng.')
else:
    st.title('Đánh giá mô hình'); k=st.slider('K',1,10,5); a=st.slider('Trọng số Hybrid',0.,1.,.6,.05); res,info=report(d,u,t,k,a)
    st.write(f"Train: {info['train']} · Test: {info['test']} · Người dùng có mẫu liên quan: {info['users']} · Mốc: {info['cutoff']}"); st.dataframe(res,hide_index=True,use_container_width=True); chart(px.bar(res.melt(id_vars='Mô hình',var_name='Chỉ số',value_name='Điểm'),x='Mô hình',y='Điểm',color='Chỉ số',barmode='group',range_y=[0,1]))
    st.info('Chia theo thời gian toàn bộ tương tác (80/20 gần đúng). Rating ≥ 4 ở tập test là liên quan. Cho phép gợi ý lại món từng dùng; đánh giá trên toàn bộ 15 món, không áp bộ lọc. Hồ sơ người dùng được giả định có sẵn trước mốc chia. Popularity là đường cơ sở theo rating trung bình.')
    st.write('Precision@K: tỷ lệ món liên quan trong K gợi ý. Recall@K: tỷ lệ món liên quan được tìm thấy. NDCG@K: chất lượng thứ tự xếp hạng. Điểm trung bình theo người dùng có ít nhất một món liên quan.')
    st.warning('Chưa xác minh nguồn thu thập tương tác; không suy diễn kết quả thành hiệu quả thực tế. Không dùng tập test để chọn trọng số cuối cùng.')
    st.download_button('Tải bảng đánh giá',res.to_csv(index=False).encode('utf-8-sig'),'evaluation.csv','text/csv')
