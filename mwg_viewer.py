re_download_data = False  # Set to True to re-download data from Gaia (will overwrite existing CSV)

if re_download_data:
    from data_downloader import download_data
    download_data(start_index=0, step_size=10000, max_index=1000000)

from data_parser import main as parse_main
parse_main()

from basic_renderer import main as render_main
render_main()