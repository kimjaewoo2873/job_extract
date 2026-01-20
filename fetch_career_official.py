import requests
import json
import time
import math

# API 설정
API_KEY = "key"
JOBS_LIST_URL = "https://www.career.go.kr/cnet/front/openapi/jobs.json"
JOB_DETAIL_URL = "https://www.career.go.kr/cnet/front/openapi/job.json"


def fetch_all_jobs() -> list:
    """전체 직업 목록 수집"""
    print("=" * 80)
    print("📚 커리어넷 직업백과 - 전체 직업 수집")
    print("=" * 80)
    print()
    
    # 첫 페이지로 전체 개수 확인
    params = {'apiKey': API_KEY, 'pageIndex': 1}
    response = requests.get(JOBS_LIST_URL, params=params, timeout=30)
    data = response.json()
    
    total = data.get('count', 0)
    page_size = data.get('pageSize', 10)
    total_pages = math.ceil(total / page_size)
    
    print(f"✅ 전체 직업: {total}개")
    print(f"   페이지: {total_pages}페이지\n")
    
    # 전체 수집
    all_jobs = []
    for page in range(1, total_pages + 1):
        params = {'apiKey': API_KEY, 'pageIndex': page}
        response = requests.get(JOBS_LIST_URL, params=params, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            jobs = data.get('jobs', [])
            all_jobs.extend(jobs)
            print(f"  [{page:2d}/{total_pages}] {len(jobs):2d}개 수집 (누적: {len(all_jobs):3d}개)")
            time.sleep(0.2)
    
    print(f"\n✅ 목록 수집 완료: {len(all_jobs)}개\n")
    return all_jobs


def fetch_job_detail(job_cd: int) -> dict:
    """직업 상세 정보 가져오기"""
    params = {'apiKey': API_KEY, 'seq': job_cd}
    response = requests.get(JOB_DETAIL_URL, params=params, timeout=30)
    
    if response.status_code == 200:
        return response.json()
    else:
        raise Exception(f"HTTP {response.status_code}")


def safe_get(data, key, default=None):
    """안전하게 값 가져오기"""
    if isinstance(data, dict):
        return data.get(key, default)
    return default


def build_job_data(basic_info: dict, detail: dict) -> dict:
    """직업 데이터 구조 생성 (summary 포함)"""
    
    # baseInfo 추출
    base = safe_get(detail, 'baseInfo', {})
    
    # === 목록 API에서 요약 정보 가져오기 ===
    # work_summary: 목록 API의 work (1줄 요약)
    work_summary_from_list = safe_get(basic_info, 'work', '')
    
    # wage_summary: 목록 API의 wage (예: "3천만원↑", "4천만원↓")
    wage_summary_from_list = safe_get(basic_info, 'wage', '')
    
    # workList에서 첫 번째 항목 (상세 설명)
    workList = safe_get(detail, 'workList', [])
    work_detail = ''
    if workList and len(workList) > 0:
        work_detail = safe_get(workList[0], 'work', '')
    
    # abilityList 간단 추출
    abilityList = safe_get(detail, 'abilityList', [])
    abilities = [safe_get(item, 'ability_name', '') for item in abilityList if item]
    
    # certiList 간단 추출
    certiList = safe_get(detail, 'certiList', [])
    certifications = [safe_get(item, 'certi', '') for item in certiList if item and safe_get(item, 'certi')]
    
    # departList 간단 추출
    departList = safe_get(detail, 'departList', [])
    departments = [safe_get(item, 'depart_name', '') for item in departList if item and safe_get(item, 'depart_name')]
    
    # 최종 구조
    return {
        # === Summary 정보 (웹페이지 요약과 동일) ===
        'summary': {
            'job_cd': safe_get(base, 'job_cd'),
            'job_nm': safe_get(base, 'job_nm'),
            'aptit_name': safe_get(base, 'aptit_name'),
            'work_summary': work_summary_from_list,  # 목록 API의 1줄 요약
            'rel_job_nm': safe_get(base, 'rel_job_nm'),
            'abilities': abilities,
            'departments': departments,
            'certifications': certifications,
            'wage': safe_get(base, 'wage'),  # 상세 API의 정확한 값 (숫자)
            'wage_summary': wage_summary_from_list,  # 목록 API의 요약 (예: "3천만원↑")
            'satisfication': safe_get(base, 'satisfication'),
            'wlb': safe_get(base, 'wlb'),
            'social': safe_get(base, 'social'),
        },
        
        # === 기본 정보 ===
        'baseInfo': {
            'job_cd': safe_get(base, 'job_cd'),
            'job_nm': safe_get(base, 'job_nm'),
            'seq': safe_get(base, 'seq'),
            'aptit_name': safe_get(base, 'aptit_name'),
            'std_job_nm': safe_get(base, 'std_job_nm'),
            'std_job_cd': safe_get(base, 'std_job_cd'),
            'emp_job_nm': safe_get(base, 'emp_job_nm'),
            'emp_job_cd': safe_get(base, 'emp_job_cd'),
            'rel_job_nm': safe_get(base, 'rel_job_nm'),
            'wage': safe_get(base, 'wage'),
            'wage_source': safe_get(base, 'wage_source', ''),
            'satisfication': safe_get(base, 'satisfication'),
            'satisfi_source': safe_get(base, 'satisfi_source', ''),
            'wlb': safe_get(base, 'wlb'),
            'social': safe_get(base, 'social'),
            'tag': safe_get(base, 'tag'),
            'views': safe_get(base, 'views', 0),
            'likes': safe_get(base, 'likes', 0),
            'INTRST_JOB_YN': safe_get(base, 'INTRST_JOB_YN'),
            'edit_dt': safe_get(base, 'edit_dt'),
            'reg_dt': safe_get(base, 'reg_dt'),
        },
        'workList': workList,
        'interestList': safe_get(detail, 'interestList', []),
        'aptitudeList': safe_get(detail, 'aptitudeList', []),
        'abilityList': abilityList,
        'departList': departments if departments else [],
        'certiList': certiList,
        'researchList': safe_get(detail, 'researchList', []),
        'jobReadyList': {
            'recruit': safe_get(safe_get(detail, 'jobReadyList', {}), 'recruit', []),
            'certificate': safe_get(safe_get(detail, 'jobReadyList', {}), 'certificate', []),
            'training': safe_get(safe_get(detail, 'jobReadyList', {}), 'training', []),
            'curriculum': safe_get(safe_get(detail, 'jobReadyList', {}), 'curriculum', []),
        },
        'jobRelOrgList': safe_get(detail, 'jobRelOrgList', []),
        'forecastList': safe_get(detail, 'forecastList', []),
        'performList': {
            'environment': safe_get(safe_get(detail, 'performList', {}), 'environment', []),
            'perform': safe_get(safe_get(detail, 'performList', {}), 'perform', []),
            'knowledge': safe_get(safe_get(detail, 'performList', {}), 'knowledge', []),
        },
        'eduChart': safe_get(detail, 'eduChart', []),
        'majorChart': safe_get(detail, 'majorChart', []),
        'indicatorChart': safe_get(detail, 'indicatorChart', []),
        'relVideoList': safe_get(detail, 'relVideoList', []),
        'relSolList': safe_get(detail, 'relSolList', []),
        'relJinsolList': safe_get(detail, 'relJinsolList', []),
        'tagList': safe_get(detail, 'tagList', []),
    }


def main():
    # Step 1: 목록 수집
    all_jobs = fetch_all_jobs()
    
    # Step 2: 상세 정보 수집
    print("=" * 80)
    print(f"📖 상세 정보 수집 ({len(all_jobs)}개)")
    print("=" * 80)
    print(f"⏱️  예상 시간: 약 {len(all_jobs) * 0.5 / 60:.1f}분\n")
    
    results = []
    failed = []
    
    for idx, job in enumerate(all_jobs, 1):
        job_nm = job.get('job_nm', '')
        job_cd = job.get('job_cd', '')
        
        # 진행 표시
        name = job_nm[:25].ljust(25)
        print(f"  [{idx:3d}/{len(all_jobs)}] {name} (코드: {job_cd:4d})", end=' ')
        
        try:
            # 상세 정보 가져오기
            detail = fetch_job_detail(job_cd)
            
            # 데이터 구조 생성
            job_data = build_job_data(job, detail)
            results.append(job_data)
            
            print("✅")
            
        except Exception as e:
            failed.append({'job_cd': job_cd, 'job_nm': job_nm, 'error': str(e)})
            print(f"❌ {e}")
        
        time.sleep(0.5)
        
        # 중간 저장 (100개마다)
        if idx % 100 == 0:
            print(f"\n  💾 중간 저장... (현재 {len(results)}개)\n")
            with open('temp_jobs.json', 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
    
    # Step 3: 최종 저장
    print()
    print("=" * 80)
    print("💾 결과 저장")
    print("=" * 80)
    
    with open('career_jobs_final.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"✅ career_jobs_final.json ({len(results)}개)")
    
    if failed:
        with open('failed_jobs.json', 'w', encoding='utf-8') as f:
            json.dump(failed, f, ensure_ascii=False, indent=2)
        print(f"⚠️  failed_jobs.json ({len(failed)}개)")
    
    stats = {
        'total': len(all_jobs),
        'success': len(results),
        'failed': len(failed),
        'success_rate': f"{len(results)/len(all_jobs)*100:.2f}%"
    }
    
    with open('stats.json', 'w', encoding='utf-8') as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)
    print(f"✅ stats.json")
    
    print()
    print("=" * 80)
    print("✅ 완료!")
    print("=" * 80)
    print(f"\n📊 결과:")
    print(f"   성공: {len(results)}개")
    print(f"   실패: {len(failed)}개")
    print(f"   성공률: {stats['success_rate']}\n")


if __name__ == '__main__':
    main()